<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use Illuminate\Support\Carbon;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Storage;

class AdminMovieController extends Controller
{
    public function store(Request $request)
{
    $request->validate([
        'title'            => 'required|string|max:100',
        'genre'            => 'required|string|max:200',
        'description'      => 'required|string|max:1000',
        'releaseDate'      => 'required|date',
        'playingTime'      => 'required|integer|min:1|max:30',
        'duration_minutes' => 'required|integer|min:60|max:240',
        'ageRating'        => 'required|in:SU,13+,17+',
        'price'            => 'required|integer|min:1000|max:100000000',
        'poster'           => 'required|image|mimes:jpg,jpeg,png',

        'studio_ids'       => 'required|array|min:1',
        'studio_ids.*'     => 'exists:studios,studio_id',
    ]);

    DB::beginTransaction();

    try {
        // 1️⃣ Insert movie product
        $releaseDate = Carbon::parse(
            $request->releaseDate,
            config('app.timezone') ?? 'UTC'
        )->startOfDay();

        $productId = DB::table('ticket_products')->insertGetId([
            'category_id'       => 1, // Movie
            'name'              => $request->title,
            'description'       => $request->description,
            'genre'             => $request->genre,
            'base_price'        => $request->price,
            'requires_schedule' => 1,
            'requires_seat'     => 1,
            'duration_minutes'  => $request->duration_minutes,
            'age_rating'        => $request->ageRating,
        ], DB::connection()->getDriverName() === 'pgsql' ? 'product_id' : null);

        // 2️⃣ Store poster
        $path = $request->file('poster')->store('posters', 'public');

        DB::table('product_media')->insert([
            'product_id' => $productId,
            'media_type' => 'poster',
            'media_url'  => $path,
        ]);

        // 3️⃣ Generate schedules ONLY for selected studios
        $insertedSchedules = $this->generateSchedules(
            $productId,
            $request->studio_ids,
            $request->playingTime,
            $request->duration_minutes,
            $releaseDate
        );

        if ($insertedSchedules === 0) {
            DB::rollBack();

            return response()->json([
                'type'    => 'studio_full',
                'message' => 'All selected studios are fully booked.'
            ], 409);
        }

        // ✅ IMPORTANT
        DB::commit();

        // ✅ SUCCESS RESPONSE (THIS WAS MISSING)
        return response()->json([
            'message'    => 'Movie created successfully',
            'product_id' => $productId
        ], 201);

    } catch (\Exception $e) {
        DB::rollBack();

            return response()->json([
                'error' => 'Failed to create movie',
                'detail' => $e->getMessage()
            ], 500);
        }
    }

    public function update(Request $request, int $productId)
    {
        $request->validate([
            'title'            => 'required|string|max:100',
            'genre'            => 'required|string|max:200',
            'description'      => 'required|string|max:1000',
            'duration_minutes' => 'required|integer|min:60|max:240',
            'ageRating'        => 'required|in:SU,13+,17+',
            'price'            => 'required|numeric|min:1000|max:100000000',
            'poster'           => 'nullable|image|mimes:jpg,jpeg,png'
        ]);

        DB::beginTransaction();

        try {
            $movie = DB::table('ticket_products')
                ->where('product_id', $productId)
                ->where('category_id', 1)
                ->first();

            if (!$movie) {
                DB::rollBack();

                return response()->json([
                    'error' => 'Movie not found or not a category 1 product'
                ], 404);
            }

            // Run the update even if values are unchanged so a no-op still counts as success
            DB::table('ticket_products')
                ->where('product_id', $productId)
                ->update([
                    'name'             => $request->title,
                    'description'      => $request->description,
                    'genre'            => $request->genre,
                    'base_price'       => $request->price,
                    'duration_minutes' => $request->duration_minutes,
                    'age_rating'       => $request->ageRating,
                ]);

            if ($request->hasFile('poster')) {
                $path = $request->file('poster')->store('posters', 'public');

                $existing = DB::table('product_media')
                    ->where('product_id', $productId)
                    ->where('media_type', 'poster')
                    ->first();

                if ($existing) {
                    DB::table('product_media')
                        ->where('id', $existing->id)
                        ->update(['media_url' => $path]);
                } else {
                    DB::table('product_media')->insert([
                        'product_id' => $productId,
                        'media_type' => 'poster',
                        'media_url'  => $path,
                    ]);
                }
            }

            DB::commit();

            return response()->json(['message' => 'Movie updated']);
        } catch (\Exception $e) {
            DB::rollBack();

            return response()->json([
                'error' => 'Failed to update movie',
                'detail' => $e->getMessage()
            ], 500);
        }
    }
    // private function generateSchedules($productId, $days, $duration)
    // {
    //     $days = (int) $days;
    //     $duration = (int) $duration;
    //     return response()->json([
    //         'error'  => 'Failed to create movie',
    //         'detail' => $e->getMessage()
    //     ], 500);
    // }
    private function generateSchedules($productId, $studioIds, $days, $duration, Carbon $startDate)
    {
        $days     = (int) $days;
        $duration = (int) $duration;
        $inserted = 0;

        foreach ($studioIds as $studioId) {
            foreach (range(0, $days - 1) as $day) {

                $dayStart  = $startDate->copy()->addDays($day)->setTime(10, 0);
                $dayCutoff = $startDate->copy()->addDays($day)->setTime(23, 40);
                $time      = $dayStart->copy();

                while ($time->lt($dayCutoff)) {
                    $start = $time->copy();
                    $end   = $start->copy()->addMinutes($duration);

                    if ($end->gt($dayCutoff)) {
                        break;
                    }

                    $isOccupied = DB::table('schedules')
                        ->where('studio_id', $studioId)
                        ->where(function ($q) use ($start, $end) {
                            $q->where('start_datetime', '<', $end)
                              ->where('end_datetime',   '>', $start);
                        })
                        ->exists();

                    if (!$isOccupied) {
                        DB::table('schedules')->insert([
                            'product_id'     => $productId,
                            'studio_id'      => $studioId,
                            'start_datetime' => $start,
                            'end_datetime'   => $end,
                        ]);
                        $inserted++;
                    }

                    $time->addMinutes($duration + 20);
                }
            }
        }

        return $inserted;
    }

    public function destroy(int $productId)
    {
        DB::beginTransaction();

        try {
            $movie = DB::table('ticket_products')
                ->where('product_id', $productId)
                ->where('category_id', 1)
                ->first();

            if (!$movie) {
                return response()->json([
                    'error' => 'Movie not found'
                ], 404);
            }

            DB::table('schedules')
                ->where('product_id', $productId)
                ->delete();

            DB::table('product_media')
                ->where('product_id', $productId)
                ->delete();

            DB::table('ticket_products')
                ->where('product_id', $productId)
                ->delete();

            DB::commit();

            return response()->json([
                'message' => 'Movie deleted successfully'
            ]);

        } catch (\Exception $e) {
            DB::rollBack();

            return response()->json([
                'error' => 'Failed to delete movie',
                'detail' => $e->getMessage()
            ], 500);
        }
    }
}

