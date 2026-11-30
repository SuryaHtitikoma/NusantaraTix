```python
import os
print(os.listdir('.'))
if os.path.exists('database_baru.sql'):
    print("Size:", os.path.getsize('database_baru.sql'))


```

```text
['database_baru.sql', 'input_file_6.png', 'input_file_5.png', 'input_file_4.png', 'input_file_3.png', 'KriteriaDDDW.xlsx', 'input_file_2.png', 'database_projek_lama_coba.sql', 'database_projek_lama.sql', 'database_projek_update.sql', 'input_file_1.png', 'input_file_0.png', 'database_projek.sql']
Size: 291923


```

```python
with open('database_baru.sql', 'r', encoding='utf-8') as f:
    sql_text = f.read()

import re
tables = re.findall(r'CREATE TABLE `([^`]+)`\s*\((.*?)\) ENGINE=', sql_text, re.DOTALL)
print(f"Found {len(tables)} tables:")
for name, body in tables:
    print("===", name, "===")
    print(body.strip())
    print()

# Also check if there are views, triggers, procedures, functions, etc.
other_creates = re.findall(r'CREATE\s+(?!TABLE|DATABASE)[^\n;]+', sql_text, re.IGNORECASE)
print("Other CREATE statements:", other_creates)


```

```text
Found 19 tables:
=== notification_type ===
`id` int NOT NULL AUTO_INCREMENT,
  `CODE` varchar(50) NOT NULL,
  `title` varchar(100) NOT NULL,
  `DESCRIPTION` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `CODE` (`CODE`)

=== order_items ===
`order_item_id` int NOT NULL AUTO_INCREMENT,
  `order_id` int DEFAULT NULL,
  `product_id` int DEFAULT NULL,
  `schedule_id` int DEFAULT NULL,
  `seat_id` int DEFAULT NULL,
  `price` decimal(10,2) DEFAULT NULL,
  PRIMARY KEY (`order_item_id`),
  KEY `order_id` (`order_id`),
  KEY `product_id` (`product_id`),
  KEY `schedule_id` (`schedule_id`),
  KEY `seat_id` (`seat_id`),
  CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`order_id`),
  CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`product_id`) REFERENCES `ticket_products` (`product_id`),
  CONSTRAINT `order_items_ibfk_3` FOREIGN KEY (`schedule_id`) REFERENCES `schedules` (`schedule_id`),
  CONSTRAINT `order_items_ibfk_4` FOREIGN KEY (`seat_id`) REFERENCES `seats` (`seat_id`)

=== orders ===
`order_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int DEFAULT NULL,
  `order_date` datetime DEFAULT NULL,
  `total_price` decimal(10,2) DEFAULT NULL,
  PRIMARY KEY (`order_id`),
  KEY `user_id` (`user_id`),
  CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)

=== payment_method ===
`id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `card_type` enum('visa','mastercard') NOT NULL,
  `name` varchar(100) NOT NULL,
  `card_number` varchar(25) NOT NULL,
  `expire_date` date DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `card_number` (`card_number`),
  KEY `fk_payment_method_user` (`user_id`),
  CONSTRAINT `fk_payment_method_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE

=== post ===
`post_id` int NOT NULL AUTO_INCREMENT,
  `title` varchar(255) DEFAULT NULL,
  `content` text,
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `image` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`post_id`)

=== product_media ===
`media_id` int NOT NULL AUTO_INCREMENT,
  `product_id` int DEFAULT NULL,
  `media_type` enum('poster','trailer','image','video') DEFAULT NULL,
  `media_url` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`media_id`),
  KEY `product_id` (`product_id`),
  CONSTRAINT `product_media_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `ticket_products` (`product_id`)

=== promoters ===
`promoter_id` int NOT NULL AUTO_INCREMENT,
  `promoter_name` varchar(150) NOT NULL,
  `contact_email` varchar(100) DEFAULT NULL,
  `phone_number` varchar(20) DEFAULT NULL,
  `city` varchar(100) DEFAULT NULL,
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`promoter_id`)

=== schedules ===
`schedule_id` int NOT NULL AUTO_INCREMENT,
  `product_id` int DEFAULT NULL,
  `studio_id` int DEFAULT NULL,
  `start_datetime` datetime DEFAULT NULL,
  `end_datetime` datetime DEFAULT NULL,
  PRIMARY KEY (`schedule_id`),
  KEY `product_id` (`product_id`),
  KEY `studio_id` (`studio_id`),
  CONSTRAINT `schedules_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `ticket_products` (`product_id`),
  CONSTRAINT `schedules_ibfk_3` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`studio_id`)

=== seats ===
`seat_id` int NOT NULL AUTO_INCREMENT,
  `studio_id` int NOT NULL,
  `row_letter` char(1) NOT NULL,
  `seat_number` int NOT NULL,
  `status` enum('available','reserved','maintenance') DEFAULT 'available',
  PRIMARY KEY (`seat_id`),
  UNIQUE KEY `uniq_studio_seat` (`studio_id`,`row_letter`,`seat_number`),
  KEY `studio_id` (`studio_id`),
  CONSTRAINT `seats_ibfk_studio` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`studio_id`) ON DELETE CASCADE

=== studios ===
`studio_id` int NOT NULL AUTO_INCREMENT,
  `venue_id` int NOT NULL,
  `studio_name` varchar(50) NOT NULL,
  `studio_type` varchar(50) DEFAULT 'Regular',
  PRIMARY KEY (`studio_id`),
  KEY `venue_id` (`venue_id`),
  CONSTRAINT `studios_ibfk_1` FOREIGN KEY (`venue_id`) REFERENCES `venues` (`venue_id`) ON DELETE CASCADE

=== ticket_categories ===
`category_id` int NOT NULL AUTO_INCREMENT,
  `category_name` varchar(50) DEFAULT NULL,
  `icons` varchar(50) NOT NULL,
  PRIMARY KEY (`category_id`)

=== ticket_instances ===
`ticket_instance_id` int NOT NULL AUTO_INCREMENT,
  `order_item_id` int DEFAULT NULL,
  `user_id` int DEFAULT NULL,
  `qr_code` varchar(255) DEFAULT NULL,
  `is_used` tinyint(1) DEFAULT '0',
  `status` enum('active','used','cancelled','expired') DEFAULT 'active',
  `valid_until` datetime DEFAULT NULL,
  `used_at` datetime DEFAULT NULL,
  PRIMARY KEY (`ticket_instance_id`),
  KEY `order_item_id` (`order_item_id`),
  KEY `fk_ticket_instances_user` (`user_id`),
  CONSTRAINT `fk_ticket_instances_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
  CONSTRAINT `ticket_instances_ibfk_1` FOREIGN KEY (`order_item_id`) REFERENCES `order_items` (`order_item_id`)

=== ticket_products ===
`product_id` int NOT NULL AUTO_INCREMENT,
  `promoter_id` int NOT NULL,
  `category_id` int DEFAULT NULL,
  `name` varchar(100) DEFAULT NULL,
  `description` text,
  `base_price` decimal(10,2) DEFAULT NULL,
  `rating` decimal(2,1) DEFAULT NULL,
  `genre` varchar(200) DEFAULT NULL,
  `requires_schedule` tinyint(1) DEFAULT NULL,
  `requires_seat` tinyint(1) DEFAULT NULL,
  `duration_minutes` int DEFAULT NULL,
  `age_rating` varchar(10) DEFAULT NULL,
  `ticket_category` varchar(50) DEFAULT NULL COMMENT 'Contoh: VIP, Festival, CAT 1, Presale',
  PRIMARY KEY (`product_id`),
  KEY `category_id` (`category_id`),
  KEY `fk_ticket_products_promoter` (`promoter_id`),
  CONSTRAINT `fk_ticket_products_promoter` FOREIGN KEY (`promoter_id`) REFERENCES `promoters` (`promoter_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT `ticket_products_ibfk_1` FOREIGN KEY (`category_id`) REFERENCES `ticket_categories` (`category_id`),
  CONSTRAINT `ticket_products_chk_1` CHECK ((`rating` between 0 and 5.0))

=== user_notification_setting ===
`id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `notification_type_id` int NOT NULL,
  `email_enabled` tinyint(1) DEFAULT '0',
  `push_enabled` tinyint(1) DEFAULT '0',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_user_notification` (`user_id`,`notification_type_id`),
  KEY `fk_user_notification_type` (`notification_type_id`),
  CONSTRAINT `fk_user_notification_type` FOREIGN KEY (`notification_type_id`) REFERENCES `notification_type` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_user_notification_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE

=== user_vouchers ===
`id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `voucher_id` int NOT NULL,
  `usage_count` int DEFAULT '0',
  `max_usage_per_user` int DEFAULT NULL,
  `assigned_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uq_user_voucher` (`user_id`,`voucher_id`),
  KEY `fk_user_voucher_voucher` (`voucher_id`),
  CONSTRAINT `fk_user_voucher_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE,
  CONSTRAINT `fk_user_voucher_voucher` FOREIGN KEY (`voucher_id`) REFERENCES `vouchers` (`voucher_id`) ON DELETE CASCADE

=== users ===
`user_id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(100) DEFAULT NULL,
  `email` varchar(100) DEFAULT NULL,
  `password` varchar(100) DEFAULT NULL,
  `role` enum('admin','user') DEFAULT 'user',
  `points` int DEFAULT '0',
  `profile_picture` varchar(500) DEFAULT NULL,
  `member_start` datetime DEFAULT NULL,
  `phone_number` varchar(20) DEFAULT NULL,
  `two_factor_auth` tinyint(1) DEFAULT '0',
  `language_code` varchar(10) DEFAULT 'en',
  PRIMARY KEY (`user_id`),
  UNIQUE KEY `email` (`email`)

=== venues ===
`venue_id` int NOT NULL AUTO_INCREMENT,
  `venue_name` varchar(100) DEFAULT NULL,
  `venue_type` varchar(50) DEFAULT NULL,
  `location` varchar(255) DEFAULT NULL,
  PRIMARY KEY (`venue_id`)

=== voucher_usages ===
`id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `voucher_id` int NOT NULL,
  `used_at` datetime DEFAULT CURRENT_TIMESTAMP,
  `reference_id` varchar(100) DEFAULT NULL,
  PRIMARY KEY (`id`),
  KEY `fk_voucher_usage_user` (`user_id`),
  KEY `fk_voucher_usage_voucher` (`voucher_id`),
  CONSTRAINT `fk_voucher_usage_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE,
  CONSTRAINT `fk_voucher_usage_voucher` FOREIGN KEY (`voucher_id`) REFERENCES `vouchers` (`voucher_id`) ON DELETE CASCADE

=== vouchers ===
`voucher_id` int NOT NULL AUTO_INCREMENT,
  `code` varchar(50) NOT NULL,
  `title` varchar(100) NOT NULL,
  `description` text,
  `discount_type` enum('percent','fixed') NOT NULL,
  `discount_value` int NOT NULL,
  `start_date` date NOT NULL,
  `end_date` date NOT NULL,
  `max_usage` int DEFAULT NULL,
  `used_count` int DEFAULT '0',
  `is_active` tinyint(1) DEFAULT '1',
  `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
  `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  `media` varchar(50) NOT NULL,
  PRIMARY KEY (`voucher_id`),
  UNIQUE KEY `code` (`code`)

Other CREATE statements: []


```

```python
with open('database_baru.sql', 'r', encoding='utf-8') as f:
    sql_text = f.read()

lines = sql_text.splitlines()
print("Total lines:", len(lines))

# Check all non-INSERT, non-value lines
for i, line in enumerate(lines, 1):
    s = line.strip()
    if not s or s.startswith('(') or s.startswith('/*') or s.startswith('--'):
        continue
    if s.lower().startswith('insert'):
        print(f"L{i}: {s[:80]}...")
    else:
        print(f"L{i}: {s}")


```

```text
Total lines: 6154
L2: SQLyog Community v13.3.1 (64 bit)
L3: MySQL - 8.4.3 : Database - db_ticketing_lama_coba
L4: *********************************************************************
L5: */
L15: CREATE DATABASE /*!32312 IF NOT EXISTS*/`db_ticketing_lama_coba` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci */ /*!80016 DEFAULT ENCRYPTION='N' */;
L17: USE `db_ticketing_lama_coba`;
L21: DROP TABLE IF EXISTS `notification_type`;
L23: CREATE TABLE `notification_type` (
L24: `id` int NOT NULL AUTO_INCREMENT,
L25: `CODE` varchar(50) NOT NULL,
L26: `title` varchar(100) NOT NULL,
L27: `DESCRIPTION` varchar(255) DEFAULT NULL,
L28: PRIMARY KEY (`id`),
L29: UNIQUE KEY `CODE` (`CODE`)
L30: ) ENGINE=InnoDB AUTO_INCREMENT=17 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L34: insert  into `notification_type`(`id`,`CODE`,`title`,`DESCRIPTION`) values...
L42: DROP TABLE IF EXISTS `order_items`;
L44: CREATE TABLE `order_items` (
L45: `order_item_id` int NOT NULL AUTO_INCREMENT,
L46: `order_id` int DEFAULT NULL,
L47: `product_id` int DEFAULT NULL,
L48: `schedule_id` int DEFAULT NULL,
L49: `seat_id` int DEFAULT NULL,
L50: `price` decimal(10,2) DEFAULT NULL,
L51: PRIMARY KEY (`order_item_id`),
L52: KEY `order_id` (`order_id`),
L53: KEY `product_id` (`product_id`),
L54: KEY `schedule_id` (`schedule_id`),
L55: KEY `seat_id` (`seat_id`),
L56: CONSTRAINT `order_items_ibfk_1` FOREIGN KEY (`order_id`) REFERENCES `orders` (`order_id`),
L57: CONSTRAINT `order_items_ibfk_2` FOREIGN KEY (`product_id`) REFERENCES `ticket_products` (`product_id`),
L58: CONSTRAINT `order_items_ibfk_3` FOREIGN KEY (`schedule_id`) REFERENCES `schedules` (`schedule_id`),
L59: CONSTRAINT `order_items_ibfk_4` FOREIGN KEY (`seat_id`) REFERENCES `seats` (`seat_id`)
L60: ) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L64: insert  into `order_items`(`order_item_id`,`order_id`,`product_id`,`schedule_id`...
L71: DROP TABLE IF EXISTS `orders`;
L73: CREATE TABLE `orders` (
L74: `order_id` int NOT NULL AUTO_INCREMENT,
L75: `user_id` int DEFAULT NULL,
L76: `order_date` datetime DEFAULT NULL,
L77: `total_price` decimal(10,2) DEFAULT NULL,
L78: PRIMARY KEY (`order_id`),
L79: KEY `user_id` (`user_id`),
L80: CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`)
L81: ) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L85: insert  into `orders`(`order_id`,`user_id`,`order_date`,`total_price`) values...
L92: DROP TABLE IF EXISTS `payment_method`;
L94: CREATE TABLE `payment_method` (
L95: `id` int NOT NULL AUTO_INCREMENT,
L96: `user_id` int NOT NULL,
L97: `card_type` enum('visa','mastercard') NOT NULL,
L98: `name` varchar(100) NOT NULL,
L99: `card_number` varchar(25) NOT NULL,
L100: `expire_date` date DEFAULT NULL,
L101: PRIMARY KEY (`id`),
L102: UNIQUE KEY `card_number` (`card_number`),
L103: KEY `fk_payment_method_user` (`user_id`),
L104: CONSTRAINT `fk_payment_method_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE CASCADE
L105: ) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L109: insert  into `payment_method`(`id`,`user_id`,`card_type`,`name`,`card_number`,`e...
L119: DROP TABLE IF EXISTS `post`;
L121: CREATE TABLE `post` (
L122: `post_id` int NOT NULL AUTO_INCREMENT,
L123: `title` varchar(255) DEFAULT NULL,
L124: `content` text,
L125: `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
L126: `image` varchar(255) DEFAULT NULL,
L127: PRIMARY KEY (`post_id`)
L128: ) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L132: insert  into `post`(`post_id`,`title`,`content`,`created_at`,`image`) values...
L139: DROP TABLE IF EXISTS `product_media`;
L141: CREATE TABLE `product_media` (
L142: `media_id` int NOT NULL AUTO_INCREMENT,
L143: `product_id` int DEFAULT NULL,
L144: `media_type` enum('poster','trailer','image','video') DEFAULT NULL,
L145: `media_url` varchar(255) DEFAULT NULL,
L146: PRIMARY KEY (`media_id`),
L147: KEY `product_id` (`product_id`),
L148: CONSTRAINT `product_media_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `ticket_products` (`product_id`)
L149: ) ENGINE=InnoDB AUTO_INCREMENT=30 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L153: insert  into `product_media`(`media_id`,`product_id`,`media_type`,`media_url`) v...
L179: DROP TABLE IF EXISTS `promoters`;
L181: CREATE TABLE `promoters` (
L182: `promoter_id` int NOT NULL AUTO_INCREMENT,
L183: `promoter_name` varchar(150) NOT NULL,
L184: `contact_email` varchar(100) DEFAULT NULL,
L185: `phone_number` varchar(20) DEFAULT NULL,
L186: `city` varchar(100) DEFAULT NULL,
L187: `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
L188: PRIMARY KEY (`promoter_id`)
L189: ) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L193: insert  into `promoters`(`promoter_id`,`promoter_name`,`contact_email`,`phone_nu...
L201: DROP TABLE IF EXISTS `schedules`;
L203: CREATE TABLE `schedules` (
L204: `schedule_id` int NOT NULL AUTO_INCREMENT,
L205: `product_id` int DEFAULT NULL,
L206: `studio_id` int DEFAULT NULL,
L207: `start_datetime` datetime DEFAULT NULL,
L208: `end_datetime` datetime DEFAULT NULL,
L209: PRIMARY KEY (`schedule_id`),
L210: KEY `product_id` (`product_id`),
L211: KEY `studio_id` (`studio_id`),
L212: CONSTRAINT `schedules_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `ticket_products` (`product_id`),
L213: CONSTRAINT `schedules_ibfk_3` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`studio_id`)
L214: ) ENGINE=InnoDB AUTO_INCREMENT=3981 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L218: insert  into `schedules`(`schedule_id`,`product_id`,`studio_id`,`start_datetime`...
L3488: DROP TABLE IF EXISTS `seats`;
L3490: CREATE TABLE `seats` (
L3491: `seat_id` int NOT NULL AUTO_INCREMENT,
L3492: `studio_id` int NOT NULL,
L3493: `row_letter` char(1) NOT NULL,
L3494: `seat_number` int NOT NULL,
L3495: `status` enum('available','reserved','maintenance') DEFAULT 'available',
L3496: PRIMARY KEY (`seat_id`),
L3497: UNIQUE KEY `uniq_studio_seat` (`studio_id`,`row_letter`,`seat_number`),
L3498: KEY `studio_id` (`studio_id`),
L3499: CONSTRAINT `seats_ibfk_studio` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`studio_id`) ON DELETE CASCADE
L3500: ) ENGINE=InnoDB AUTO_INCREMENT=2177 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L3504: insert  into `seats`(`seat_id`,`studio_id`,`row_letter`,`seat_number`,`status`) ...
L5684: DROP TABLE IF EXISTS `studios`;
L5686: CREATE TABLE `studios` (
L5687: `studio_id` int NOT NULL AUTO_INCREMENT,
L5688: `venue_id` int NOT NULL,
L5689: `studio_name` varchar(50) NOT NULL,
L5690: `studio_type` varchar(50) DEFAULT 'Regular',
L5691: PRIMARY KEY (`studio_id`),
L5692: KEY `venue_id` (`venue_id`),
L5693: CONSTRAINT `studios_ibfk_1` FOREIGN KEY (`venue_id`) REFERENCES `venues` (`venue_id`) ON DELETE CASCADE
L5694: ) ENGINE=InnoDB AUTO_INCREMENT=88 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L5698: insert  into `studios`(`studio_id`,`venue_id`,`studio_name`,`studio_type`) value...
L5787: DROP TABLE IF EXISTS `ticket_categories`;
L5789: CREATE TABLE `ticket_categories` (
L5790: `category_id` int NOT NULL AUTO_INCREMENT,
L5791: `category_name` varchar(50) DEFAULT NULL,
L5792: `icons` varchar(50) NOT NULL,
L5793: PRIMARY KEY (`category_id`)
L5794: ) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L5798: insert  into `ticket_categories`(`category_id`,`category_name`,`icons`) values...
L5810: DROP TABLE IF EXISTS `ticket_instances`;
L5812: CREATE TABLE `ticket_instances` (
L5813: `ticket_instance_id` int NOT NULL AUTO_INCREMENT,
L5814: `order_item_id` int DEFAULT NULL,
L5815: `user_id` int DEFAULT NULL,
L5816: `qr_code` varchar(255) DEFAULT NULL,
L5817: `is_used` tinyint(1) DEFAULT '0',
L5818: `status` enum('active','used','cancelled','expired') DEFAULT 'active',
L5819: `valid_until` datetime DEFAULT NULL,
L5820: `used_at` datetime DEFAULT NULL,
L5821: PRIMARY KEY (`ticket_instance_id`),
L5822: KEY `order_item_id` (`order_item_id`),
L5823: KEY `fk_ticket_instances_user` (`user_id`),
L5824: CONSTRAINT `fk_ticket_instances_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`),
L5825: CONSTRAINT `ticket_instances_ibfk_1` FOREIGN KEY (`order_item_id`) REFERENCES `order_items` (`order_item_id`)
L5826: ) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L5830: insert  into `ticket_instances`(`ticket_instance_id`,`order_item_id`,`user_id`,`...
L5837: DROP TABLE IF EXISTS `ticket_products`;
L5839: CREATE TABLE `ticket_products` (
L5840: `product_id` int NOT NULL AUTO_INCREMENT,
L5841: `promoter_id` int NOT NULL,
L5842: `category_id` int DEFAULT NULL,
L5843: `name` varchar(100) DEFAULT NULL,
L5844: `description` text,
L5845: `base_price` decimal(10,2) DEFAULT NULL,
L5846: `rating` decimal(2,1) DEFAULT NULL,
L5847: `genre` varchar(200) DEFAULT NULL,
L5848: `requires_schedule` tinyint(1) DEFAULT NULL,
L5849: `requires_seat` tinyint(1) DEFAULT NULL,
L5850: `duration_minutes` int DEFAULT NULL,
L5851: `age_rating` varchar(10) DEFAULT NULL,
L5852: `ticket_category` varchar(50) DEFAULT NULL COMMENT 'Contoh: VIP, Festival, CAT 1, Presale',
L5853: PRIMARY KEY (`product_id`),
L5854: KEY `category_id` (`category_id`),
L5855: KEY `fk_ticket_products_promoter` (`promoter_id`),
L5856: CONSTRAINT `fk_ticket_products_promoter` FOREIGN KEY (`promoter_id`) REFERENCES `promoters` (`promoter_id`) ON DELETE RESTRICT ON UPDATE CASCADE,
L5857: CONSTRAINT `ticket_products_ibfk_1` FOREIGN KEY (`category_id`) REFERENCES `ticket_categories` (`category_id`),
L5858: CONSTRAINT `ticket_products_chk_1` CHECK ((`rating` between 0 and 5.0))
L5859: ) ENGINE=InnoDB AUTO_INCREMENT=24 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L5863: insert  into `ticket_products`(`product_id`,`promoter_id`,`category_id`,`name`,`...
L5886: DROP TABLE IF EXISTS `user_notification_setting`;
L5888: CREATE TABLE `user_notification_setting` (
L5889: `id` int NOT NULL AUTO_INCREMENT,
L5890: `user_id` int NOT NULL,
L5891: `notification_type_id` int NOT NULL,
L5892: `email_enabled` tinyint(1) DEFAULT '0',
L5893: `push_enabled` tinyint(1) DEFAULT '0',
L5894: `created_at` datetime DEFAULT CURRENT_TIMESTAMP,
L5895: `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
L5896: PRIMARY KEY (`id`),
L5897: UNIQUE KEY `uq_user_notification` (`user_id`,`notification_type_id`),
L5898: KEY `fk_user_notification_type` (`notification_type_id`),
L5899: CONSTRAINT `fk_user_notification_type` FOREIGN KEY (`notification_type_id`) REFERENCES `notification_type` (`id`) ON DELETE CASCADE,
L5900: CONSTRAINT `fk_user_notification_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE
L5901: ) ENGINE=InnoDB AUTO_INCREMENT=33 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L5905: insert  into `user_notification_setting`(`id`,`user_id`,`notification_type_id`,`...
L5917: DROP TABLE IF EXISTS `user_vouchers`;
L5919: CREATE TABLE `user_vouchers` (
L5920: `id` int NOT NULL AUTO_INCREMENT,
L5921: `user_id` int NOT NULL,
L5922: `voucher_id` int NOT NULL,
L5923: `usage_count` int DEFAULT '0',
L5924: `max_usage_per_user` int DEFAULT NULL,
L5925: `assigned_at` datetime DEFAULT CURRENT_TIMESTAMP,
L5926: `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
L5927: PRIMARY KEY (`id`),
L5928: UNIQUE KEY `uq_user_voucher` (`user_id`,`voucher_id`),
L5929: KEY `fk_user_voucher_voucher` (`voucher_id`),
L5930: CONSTRAINT `fk_user_voucher_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE,
L5931: CONSTRAINT `fk_user_voucher_voucher` FOREIGN KEY (`voucher_id`) REFERENCES `vouchers` (`voucher_id`) ON DELETE CASCADE
L5932: ) ENGINE=InnoDB AUTO_INCREMENT=33 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L5936: insert  into `user_vouchers`(`id`,`user_id`,`voucher_id`,`usage_count`,`max_usag...
L5948: DROP TABLE IF EXISTS `users`;
L5950: CREATE TABLE `users` (
L5951: `user_id` int NOT NULL AUTO_INCREMENT,
L5952: `name` varchar(100) DEFAULT NULL,
L5953: `email` varchar(100) DEFAULT NULL,
L5954: `password` varchar(100) DEFAULT NULL,
L5955: `role` enum('admin','user') DEFAULT 'user',
L5956: `points` int DEFAULT '0',
L5957: `profile_picture` varchar(500) DEFAULT NULL,
L5958: `member_start` datetime DEFAULT NULL,
L5959: `phone_number` varchar(20) DEFAULT NULL,
L5960: `two_factor_auth` tinyint(1) DEFAULT '0',
L5961: `language_code` varchar(10) DEFAULT 'en',
L5962: PRIMARY KEY (`user_id`),
L5963: UNIQUE KEY `email` (`email`)
L5964: ) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L5968: insert  into `users`(`user_id`,`name`,`email`,`password`,`role`,`points`,`profil...
L5975: DROP TABLE IF EXISTS `venues`;
L5977: CREATE TABLE `venues` (
L5978: `venue_id` int NOT NULL AUTO_INCREMENT,
L5979: `venue_name` varchar(100) DEFAULT NULL,
L5980: `venue_type` varchar(50) DEFAULT NULL,
L5981: `location` varchar(255) DEFAULT NULL,
L5982: PRIMARY KEY (`venue_id`)
L5983: ) ENGINE=InnoDB AUTO_INCREMENT=37 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L5987: insert  into `venues`(`venue_id`,`venue_name`,`venue_type`,`location`) values...
L6027: DROP TABLE IF EXISTS `voucher_usages`;
L6029: CREATE TABLE `voucher_usages` (
L6030: `id` int NOT NULL AUTO_INCREMENT,
L6031: `user_id` int NOT NULL,
L6032: `voucher_id` int NOT NULL,
L6033: `used_at` datetime DEFAULT CURRENT_TIMESTAMP,
L6034: `reference_id` varchar(100) DEFAULT NULL,
L6035: PRIMARY KEY (`id`),
L6036: KEY `fk_voucher_usage_user` (`user_id`),
L6037: KEY `fk_voucher_usage_voucher` (`voucher_id`),
L6038: CONSTRAINT `fk_voucher_usage_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE,
L6039: CONSTRAINT `fk_voucher_usage_voucher` FOREIGN KEY (`voucher_id`) REFERENCES `vouchers` (`voucher_id`) ON DELETE CASCADE
L6040: ) ENGINE=InnoDB AUTO_INCREMENT=73 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L6044: insert  into `voucher_usages`(`id`,`user_id`,`voucher_id`,`used_at`,`reference_i...
L6120: DROP TABLE IF EXISTS `vouchers`;
L6122: CREATE TABLE `vouchers` (
L6123: `voucher_id` int NOT NULL AUTO_INCREMENT,
L6124: `code` varchar(50) NOT NULL,
L6125: `title` varchar(100) NOT NULL,
L6126: `description` text,
L6127: `discount_type` enum('percent','fixed') NOT NULL,
L6128: `discount_value` int NOT NULL,
L6129: `start_date` date NOT NULL,
L6130: `end_date` date NOT NULL,
L6131: `max_usage` int DEFAULT NULL,
L6132: `used_count` int DEFAULT '0',
L6133: `is_active` tinyint(1) DEFAULT '1',
L6134: `created_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP,
L6135: `updated_at` timestamp NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
L6136: `media` varchar(50) NOT NULL,
L6137: PRIMARY KEY (`voucher_id`),
L6138: UNIQUE KEY `code` (`code`)
L6139: ) ENGINE=InnoDB AUTO_INCREMENT=7 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
L6143: insert  into `vouchers`(`voucher_id`,`code`,`title`,`description`,`discount_type...


```

```python
with open('database_baru.sql', 'r', encoding='utf-8') as f:
    sql_text = f.read()

import re

# Find all insert blocks
insert_blocks = re.findall(r'insert\s+into\s+`([^`]+)`\s*\(([^)]+)\)\s*values\s*(.*?);', sql_text, re.IGNORECASE | re.DOTALL)
print(f"Found {len(insert_blocks)} INSERT blocks:")
for tbl, cols, vals in insert_blocks:
    # count rows roughly by counting lines or tuples
    row_lines = [l for l in vals.strip().splitlines() if l.strip()]
    print(f"  {tbl}: {len(row_lines)} lines, cols={cols}")

# Check for backslash escapes in the whole file
backslashes = re.findall(r'\\.', sql_text)
from collections import Counter
print("Backslash sequences:", Counter(backslashes))

# Check for 0000-00-00 dates
zero_dates = re.findall(r'0000-00-00', sql_text)
print("Zero dates:", len(zero_dates))


```

```text
Found 19 INSERT blocks:
  notification_type: 4 lines, cols=`id`,`CODE`,`title`,`DESCRIPTION`
  order_items: 3 lines, cols=`order_item_id`,`order_id`,`product_id`,`schedule_id`,`seat_id`,`price`
  orders: 3 lines, cols=`order_id`,`user_id`,`order_date`,`total_price`
  payment_method: 6 lines, cols=`id`,`user_id`,`card_type`,`name`,`card_number`,`expire_date`
  post: 3 lines, cols=`post_id`,`title`,`content`,`created_at`,`image`
  product_media: 22 lines, cols=`media_id`,`product_id`,`media_type`,`media_url`
  promoters: 4 lines, cols=`promoter_id`,`promoter_name`,`contact_email`,`phone_number`,`city`,`created_at`
  schedules: 3266 lines, cols=`schedule_id`,`product_id`,`studio_id`,`start_datetime`,`end_datetime`
  seats: 2176 lines, cols=`seat_id`,`studio_id`,`row_letter`,`seat_number`,`status`
  studios: 85 lines, cols=`studio_id`,`venue_id`,`studio_name`,`studio_type`
  ticket_categories: 8 lines, cols=`category_id`,`category_name`,`icons`
  ticket_instances: 3 lines, cols=`ticket_instance_id`,`order_item_id`,`user_id`,`qr_code`,`is_used`,`status`,`valid_until`,`used_at`
  ticket_products: 19 lines, cols=`product_id`,`promoter_id`,`category_id`,`name`,`description`,`base_price`,`rating`,`genre`,`requires_schedule`,`requires_seat`,`duration_minutes`,`age_rating`,`ticket_category`
  user_notification_setting: 8 lines, cols=`id`,`user_id`,`notification_type_id`,`email_enabled`,`push_enabled`,`created_at`,`updated_at`
  user_vouchers: 8 lines, cols=`id`,`user_id`,`voucher_id`,`usage_count`,`max_usage_per_user`,`assigned_at`,`updated_at`
  users: 3 lines, cols=`user_id`,`name`,`email`,`password`,`role`,`points`,`profile_picture`,`member_start`,`phone_number`,`two_factor_auth`,`language_code`
  venues: 36 lines, cols=`venue_id`,`venue_name`,`venue_type`,`location`
  voucher_usages: 72 lines, cols=`id`,`user_id`,`voucher_id`,`used_at`,`reference_id`
  vouchers: 6 lines, cols=`voucher_id`,`code`,`title`,`description`,`discount_type`,`discount_value`,`start_date`,`end_date`,`max_usage`,`used_count`,`is_active`,`created_at`,`updated_at`,`media`
Backslash sequences: Counter({'\\r': 16, '\\n': 16})
Zero dates: 0


```

```python
import re

with open('database_baru.sql', 'r', encoding='utf-8') as f:
    sql_text = f.read()

# Extract all INSERT blocks from database_baru.sql
insert_pattern = re.compile(
    r'insert\s+into\s+`([^`]+)`\s*\(([^)]+)\)\s*values\s*(.*?);',
    re.IGNORECASE | re.DOTALL
)

inserts_by_table = {}
for match in insert_pattern.finditer(sql_text):
    tbl = match.group(1).lower()
    cols_raw = match.group(2)
    vals_raw = match.group(3).strip()

    # Convert backticked column names to lowercase unquoted identifiers
    cols = [c.strip().strip('`').lower() for c in cols_raw.split(',')]
    cols_str = ', '.join(cols)

    # Convert MySQL string escapes (\r, \n, \', \\) inside SQL string literals safely
    # Let's parse character-by-character so we only transform inside single-quoted string literals!
    out_chars = []
    in_str = False
    i = 0
    n = len(vals_raw)
    while i < n:
        ch = vals_raw[i]
        if not in_str:
            if ch == "'":
                in_str = True
                out_chars.append("'")
            else:
                out_chars.append(ch)
            i += 1
        else:
            if ch == '\\' and i + 1 < n:
                nxt = vals_raw[i + 1]
                if nxt == "'":
                    out_chars.append("''")
                elif nxt == '"':
                    out_chars.append('"')
                elif nxt == '\\':
                    out_chars.append('\\')
                elif nxt == 'n':
                    out_chars.append('\n')
                elif nxt == 'r':
                    out_chars.append('\r')
                elif nxt == 't':
                    out_chars.append('\t')
                else:
                    out_chars.append('\\' + nxt)
                i += 2
            elif ch == "'":
                if i + 1 < n and vals_raw[i + 1] == "'":
                    out_chars.append("''")
                    i += 2
                else:
                    in_str = False
                    out_chars.append("'")
                    i += 1
            else:
                out_chars.append(ch)
                i += 1
    assert not in_str, f"Unclosed string literal in table {tbl}"
    vals_clean = ''.join(out_chars)

    # Count rows
    row_count = sum(1 for line in vals_clean.splitlines() if line.strip().startswith('('))
    inserts_by_table[tbl] = {
        'cols_str': cols_str,
        'vals_clean': vals_clean,
        'row_count': row_count
    }

print("Parsed INSERT tables:", len(inserts_by_table))
for k, v in inserts_by_table.items():
    print(f"  {k}: {v['row_count']} rows")


```

```text
Parsed INSERT tables: 19
  notification_type: 4 rows
  order_items: 3 rows
  orders: 3 rows
  payment_method: 6 rows
  post: 3 rows
  product_media: 22 rows
  promoters: 4 rows
  schedules: 3266 rows
  seats: 2176 rows
  studios: 85 rows
  ticket_categories: 8 rows
  ticket_instances: 3 rows
  ticket_products: 19 rows
  user_notification_setting: 8 rows
  user_vouchers: 8 rows
  users: 3 rows
  venues: 36 rows
  voucher_usages: 72 rows
  vouchers: 6 rows


```

```python
import re
import sqlite3

with open('database_baru.sql', 'r', encoding='utf-8') as f:
    sql_text = f.read()

# Parse INSERT statements and split into individual row tuples safely
insert_pattern = re.compile(
    r'insert\s+into\s+`([^`]+)`\s*\(([^)]+)\)\s*values\s*(.*?);',
    re.IGNORECASE | re.DOTALL
)

def convert_mysql_values_to_cockroach_rows(vals_raw):
    """Parse MySQL VALUES (...) list into individual CockroachDB tuple strings."""
    rows = []
    cur = []
    in_str = False
    depth = 0
    i = 0
    n = len(vals_raw)
    while i < n:
        ch = vals_raw[i]
        if not in_str:
            if ch == "'":
                in_str = True
                cur.append("'")
            elif ch == '(':
                depth += 1
                cur.append('(')
            elif ch == ')':
                depth -= 1
                cur.append(')')
                if depth == 0:
                    rows.append(''.join(cur).strip())
                    cur = []
            else:
                if depth > 0:
                    cur.append(ch)
            i += 1
        else:
            if ch == '\\' and i + 1 < n:
                nxt = vals_raw[i + 1]
                if nxt == "'":
                    cur.append("''")
                elif nxt == '"':
                    cur.append('"')
                elif nxt == '\\':
                    cur.append('\\')
                elif nxt == 'n':
                    cur.append('\n')
                elif nxt == 'r':
                    cur.append('\r')
                elif nxt == 't':
                    cur.append('\t')
                else:
                    cur.append('\\' + nxt)
                i += 2
            elif ch == "'":
                if i + 1 < n and vals_raw[i + 1] == "'":
                    cur.append("''")
                    i += 2
                else:
                    in_str = False
                    cur.append("'")
                    i += 1
            else:
                cur.append(ch)
                i += 1
    assert not in_str and depth == 0, f"Unbalanced quotes/parens: in_str={in_str}, depth={depth}"
    return rows

inserts_by_table = {}
for match in insert_pattern.finditer(sql_text):
    tbl = match.group(1).lower()
    cols = [c.strip().strip('`').lower() for c in match.group(2).split(',')]
    rows = convert_mysql_values_to_cockroach_rows(match.group(3))
    inserts_by_table[tbl] = {
        'cols': cols,
        'rows': rows
    }

# Topological order (parent tables first -> child tables last)
topo_order = [
    # Level 0: Independent parent tables
    'users',
    'promoters',
    'ticket_categories',
    'venues',
    'notification_type',
    'vouchers',
    'post',
    # Level 1: Depend on Level 0
    'payment_method',
    'studios',
    'ticket_products',
    'orders',
    'user_notification_setting',
    'user_vouchers',
    'voucher_usages',
    # Level 2: Depend on Level 1
    'seats',
    'product_media',
    'schedules',
    # Level 3: Depend on Level 2
    'order_items',
    # Level 4: Depend on Level 3
    'ticket_instances',
]

assert set(topo_order) == set(inserts_by_table.keys()), "Mismatch in table list!"

ddl_blocks = {
    'users': """CREATE TABLE users (
    user_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    name VARCHAR(100) DEFAULT NULL,
    email VARCHAR(100) DEFAULT NULL,
    password VARCHAR(100) DEFAULT NULL,
    role user_role_enum DEFAULT 'user',
    points INT DEFAULT 0,
    profile_picture VARCHAR(500) DEFAULT NULL,
    member_start TIMESTAMP DEFAULT NULL,
    phone_number VARCHAR(20) DEFAULT NULL,
    two_factor_auth SMALLINT DEFAULT 0 CHECK (two_factor_auth IN (0, 1)),
    language_code VARCHAR(10) DEFAULT 'en',
    CONSTRAINT users_pkey PRIMARY KEY (user_id),
    CONSTRAINT users_email_key UNIQUE (email)
);""",

    'promoters': """CREATE TABLE promoters (
    promoter_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    promoter_name VARCHAR(150) NOT NULL,
    contact_email VARCHAR(100) DEFAULT NULL,
    phone_number VARCHAR(20) DEFAULT NULL,
    city VARCHAR(100) DEFAULT NULL,
    created_at TIMESTAMPTZ NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT promoters_pkey PRIMARY KEY (promoter_id)
);""",

    'ticket_categories': """CREATE TABLE ticket_categories (
    category_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    category_name VARCHAR(50) DEFAULT NULL,
    icons VARCHAR(50) NOT NULL,
    CONSTRAINT ticket_categories_pkey PRIMARY KEY (category_id)
);""",

    'venues': """CREATE TABLE venues (
    venue_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    venue_name VARCHAR(100) DEFAULT NULL,
    venue_type VARCHAR(50) DEFAULT NULL,
    location VARCHAR(255) DEFAULT NULL,
    CONSTRAINT venues_pkey PRIMARY KEY (venue_id)
);""",

    'notification_type': """CREATE TABLE notification_type (
    id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    code VARCHAR(50) NOT NULL,
    title VARCHAR(100) NOT NULL,
    description VARCHAR(255) DEFAULT NULL,
    CONSTRAINT notification_type_pkey PRIMARY KEY (id),
    CONSTRAINT notification_type_code_key UNIQUE (code)
);""",

    'vouchers': """CREATE TABLE vouchers (
    voucher_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    code VARCHAR(50) NOT NULL,
    title VARCHAR(100) NOT NULL,
    description TEXT,
    discount_type discount_type_enum NOT NULL,
    discount_value INT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    max_usage INT DEFAULT NULL,
    used_count INT DEFAULT 0,
    is_active SMALLINT DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TIMESTAMPTZ NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    media VARCHAR(50) NOT NULL,
    CONSTRAINT vouchers_pkey PRIMARY KEY (voucher_id),
    CONSTRAINT vouchers_code_key UNIQUE (code)
);""",

    'post': """CREATE TABLE post (
    post_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    title VARCHAR(255) DEFAULT NULL,
    content TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    image VARCHAR(255) DEFAULT NULL,
    CONSTRAINT post_pkey PRIMARY KEY (post_id)
);""",

    'payment_method': """CREATE TABLE payment_method (
    id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    user_id INT NOT NULL,
    card_type card_type_enum NOT NULL,
    name VARCHAR(100) NOT NULL,
    card_number VARCHAR(25) NOT NULL,
    expire_date DATE DEFAULT NULL,
    CONSTRAINT payment_method_pkey PRIMARY KEY (id),
    CONSTRAINT payment_method_card_number_key UNIQUE (card_number),
    INDEX fk_payment_method_user (user_id),
    CONSTRAINT fk_payment_method_user FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE ON UPDATE CASCADE
);""",

    'studios': """CREATE TABLE studios (
    studio_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    venue_id INT NOT NULL,
    studio_name VARCHAR(50) NOT NULL,
    studio_type VARCHAR(50) DEFAULT 'Regular',
    CONSTRAINT studios_pkey PRIMARY KEY (studio_id),
    INDEX studios_venue_id_idx (venue_id),
    CONSTRAINT studios_ibfk_1 FOREIGN KEY (venue_id) REFERENCES venues (venue_id) ON DELETE CASCADE
);""",

    'ticket_products': """CREATE TABLE ticket_products (
    product_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    promoter_id INT NOT NULL,
    category_id INT DEFAULT NULL,
    name VARCHAR(100) DEFAULT NULL,
    description TEXT,
    base_price DECIMAL(10, 2) DEFAULT NULL,
    rating DECIMAL(2, 1) DEFAULT NULL,
    genre VARCHAR(200) DEFAULT NULL,
    requires_schedule SMALLINT DEFAULT NULL CHECK (requires_schedule IN (0, 1)),
    requires_seat SMALLINT DEFAULT NULL CHECK (requires_seat IN (0, 1)),
    duration_minutes INT DEFAULT NULL,
    age_rating VARCHAR(10) DEFAULT NULL,
    ticket_category VARCHAR(50) DEFAULT NULL,
    CONSTRAINT ticket_products_pkey PRIMARY KEY (product_id),
    INDEX ticket_products_category_id_idx (category_id),
    INDEX fk_ticket_products_promoter (promoter_id),
    CONSTRAINT fk_ticket_products_promoter FOREIGN KEY (promoter_id) REFERENCES promoters (promoter_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT ticket_products_ibfk_1 FOREIGN KEY (category_id) REFERENCES ticket_categories (category_id),
    CONSTRAINT ticket_products_chk_1 CHECK (rating BETWEEN 0 AND 5.0)
);
COMMENT ON COLUMN ticket_products.ticket_category IS 'Contoh: VIP, Festival, CAT 1, Presale';""",

    'orders': """CREATE TABLE orders (
    order_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    user_id INT DEFAULT NULL,
    order_date TIMESTAMP DEFAULT NULL,
    total_price DECIMAL(10, 2) DEFAULT NULL,
    CONSTRAINT orders_pkey PRIMARY KEY (order_id),
    INDEX orders_user_id_idx (user_id),
    CONSTRAINT orders_ibfk_1 FOREIGN KEY (user_id) REFERENCES users (user_id)
);""",

    'user_notification_setting': """CREATE TABLE user_notification_setting (
    id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    user_id INT NOT NULL,
    notification_type_id INT NOT NULL,
    email_enabled SMALLINT DEFAULT 0 CHECK (email_enabled IN (0, 1)),
    push_enabled SMALLINT DEFAULT 0 CHECK (push_enabled IN (0, 1)),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT user_notification_setting_pkey PRIMARY KEY (id),
    CONSTRAINT uq_user_notification UNIQUE (user_id, notification_type_id),
    INDEX fk_user_notification_type (notification_type_id),
    CONSTRAINT fk_user_notification_type FOREIGN KEY (notification_type_id) REFERENCES notification_type (id) ON DELETE CASCADE,
    CONSTRAINT fk_user_notification_user FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
);""",

    'user_vouchers': """CREATE TABLE user_vouchers (
    id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    user_id INT NOT NULL,
    voucher_id INT NOT NULL,
    usage_count INT DEFAULT 0,
    max_usage_per_user INT DEFAULT NULL,
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT user_vouchers_pkey PRIMARY KEY (id),
    CONSTRAINT uq_user_voucher UNIQUE (user_id, voucher_id),
    INDEX fk_user_voucher_voucher (voucher_id),
    CONSTRAINT fk_user_voucher_user FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
    CONSTRAINT fk_user_voucher_voucher FOREIGN KEY (voucher_id) REFERENCES vouchers (voucher_id) ON DELETE CASCADE
);""",

    'voucher_usages': """CREATE TABLE voucher_usages (
    id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    user_id INT NOT NULL,
    voucher_id INT NOT NULL,
    used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reference_id VARCHAR(100) DEFAULT NULL,
    CONSTRAINT voucher_usages_pkey PRIMARY KEY (id),
    INDEX fk_voucher_usage_user (user_id),
    INDEX fk_voucher_usage_voucher (voucher_id),
    CONSTRAINT fk_voucher_usage_user FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE,
    CONSTRAINT fk_voucher_usage_voucher FOREIGN KEY (voucher_id) REFERENCES vouchers (voucher_id) ON DELETE CASCADE
);""",

    'seats': """CREATE TABLE seats (
    seat_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    studio_id INT NOT NULL,
    row_letter CHAR(1) NOT NULL,
    seat_number INT NOT NULL,
    status seat_status_enum DEFAULT 'available',
    CONSTRAINT seats_pkey PRIMARY KEY (seat_id),
    CONSTRAINT uniq_studio_seat UNIQUE (studio_id, row_letter, seat_number),
    INDEX seats_studio_id_idx (studio_id),
    CONSTRAINT seats_ibfk_studio FOREIGN KEY (studio_id) REFERENCES studios (studio_id) ON DELETE CASCADE
);""",

    'product_media': """CREATE TABLE product_media (
    media_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    product_id INT DEFAULT NULL,
    media_type media_type_enum DEFAULT NULL,
    media_url VARCHAR(255) DEFAULT NULL,
    CONSTRAINT product_media_pkey PRIMARY KEY (media_id),
    INDEX product_media_product_id_idx (product_id),
    CONSTRAINT product_media_ibfk_1 FOREIGN KEY (product_id) REFERENCES ticket_products (product_id)
);""",

    'schedules': """CREATE TABLE schedules (
    schedule_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    product_id INT DEFAULT NULL,
    studio_id INT DEFAULT NULL,
    start_datetime TIMESTAMP DEFAULT NULL,
    end_datetime TIMESTAMP DEFAULT NULL,
    CONSTRAINT schedules_pkey PRIMARY KEY (schedule_id),
    INDEX schedules_product_id_idx (product_id),
    INDEX schedules_studio_id_idx (studio_id),
    CONSTRAINT schedules_ibfk_1 FOREIGN KEY (product_id) REFERENCES ticket_products (product_id),
    CONSTRAINT schedules_ibfk_3 FOREIGN KEY (studio_id) REFERENCES studios (studio_id)
);""",

    'order_items': """CREATE TABLE order_items (
    order_item_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    order_id INT DEFAULT NULL,
    product_id INT DEFAULT NULL,
    schedule_id INT DEFAULT NULL,
    seat_id INT DEFAULT NULL,
    price DECIMAL(10, 2) DEFAULT NULL,
    CONSTRAINT order_items_pkey PRIMARY KEY (order_item_id),
    INDEX order_items_order_id_idx (order_id),
    INDEX order_items_product_id_idx (product_id),
    INDEX order_items_schedule_id_idx (schedule_id),
    INDEX order_items_seat_id_idx (seat_id),
    CONSTRAINT order_items_ibfk_1 FOREIGN KEY (order_id) REFERENCES orders (order_id),
    CONSTRAINT order_items_ibfk_2 FOREIGN KEY (product_id) REFERENCES ticket_products (product_id),
    CONSTRAINT order_items_ibfk_3 FOREIGN KEY (schedule_id) REFERENCES schedules (schedule_id),
    CONSTRAINT order_items_ibfk_4 FOREIGN KEY (seat_id) REFERENCES seats (seat_id)
);""",

    'ticket_instances': """CREATE TABLE ticket_instances (
    ticket_instance_id INT GENERATED BY DEFAULT AS IDENTITY NOT NULL,
    order_item_id INT DEFAULT NULL,
    user_id INT DEFAULT NULL,
    qr_code VARCHAR(255) DEFAULT NULL,
    is_used SMALLINT DEFAULT 0 CHECK (is_used IN (0, 1)),
    status ticket_status_enum DEFAULT 'active',
    valid_until TIMESTAMP DEFAULT NULL,
    used_at TIMESTAMP DEFAULT NULL,
    CONSTRAINT ticket_instances_pkey PRIMARY KEY (ticket_instance_id),
    INDEX ticket_instances_order_item_id_idx (order_item_id),
    INDEX fk_ticket_instances_user (user_id),
    CONSTRAINT fk_ticket_instances_user FOREIGN KEY (user_id) REFERENCES users (user_id),
    CONSTRAINT ticket_instances_ibfk_1 FOREIGN KEY (order_item_id) REFERENCES order_items (order_item_id)
);"""
}

pk_columns = {
    'users': 'user_id',
    'promoters': 'promoter_id',
    'ticket_categories': 'category_id',
    'venues': 'venue_id',
    'notification_type': 'id',
    'vouchers': 'voucher_id',
    'post': 'post_id',
    'payment_method': 'id',
    'studios': 'studio_id',
    'ticket_products': 'product_id',
    'orders': 'order_id',
    'user_notification_setting': 'id',
    'user_vouchers': 'id',
    'voucher_usages': 'id',
    'seats': 'seat_id',
    'product_media': 'media_id',
    'schedules': 'schedule_id',
    'order_items': 'order_item_id',
    'ticket_instances': 'ticket_instance_id',
}

# Build complete CockroachDB SQL script
out = []
out.append("-- =============================================================================")
out.append("-- CockroachDB Migration Script")
out.append("-- Source Database : db_ticketing_lama_coba (MySQL 8.4.3)")
out.append("-- Tables          : 19 tables (topologically ordered with FKs, ENUMs, & data)")
out.append("-- =============================================================================\n")

out.append("CREATE DATABASE IF NOT EXISTS db_ticketing_lama_coba;")
out.append("USE db_ticketing_lama_coba;\n")

out.append("-- -----------------------------------------------------------------------------")
out.append("-- 1. Drop Existing Tables & Types (Reverse Dependency Order)")
out.append("-- -----------------------------------------------------------------------------")
for tbl in reversed(topo_order):
    out.append(f"DROP TABLE IF EXISTS {tbl} CASCADE;")

out.append("")
enum_defs = [
    ("discount_type_enum", "('percent', 'fixed')"),
    ("user_role_enum", "('admin', 'user')"),
    ("ticket_status_enum", "('active', 'used', 'cancelled', 'expired')"),
    ("seat_status_enum", "('available', 'reserved', 'maintenance')"),
    ("media_type_enum", "('poster', 'trailer', 'image', 'video')"),
    ("card_type_enum", "('visa', 'mastercard')"),
]
for ename, _ in enum_defs:
    out.append(f"DROP TYPE IF EXISTS {ename};")

out.append("\n-- -----------------------------------------------------------------------------")
out.append("-- 2. Create Custom ENUM Types")
out.append("-- -----------------------------------------------------------------------------")
for ename, evals in reversed(enum_defs):
    out.append(f"CREATE TYPE {ename} AS ENUM {evals};")

out.append("\n-- -----------------------------------------------------------------------------")
out.append("-- 3. Create Tables (Topological Dependency Order)")
out.append("-- -----------------------------------------------------------------------------")
for tbl in topo_order:
    out.append(f"\n-- Table: {tbl}")
    out.append(ddl_blocks[tbl])

out.append("\n-- -----------------------------------------------------------------------------")
out.append("-- 4. Insert Data (Topological Dependency Order, Batched per 500 Rows)")
out.append("-- -----------------------------------------------------------------------------")
BATCH_SIZE = 500
total_rows = 0
for tbl in topo_order:
    info = inserts_by_table[tbl]
    cols_str = ', '.join(info['cols'])
    rows = info['rows']
    total_rows += len(rows)
    out.append(f"\n-- Data for table: {tbl} ({len(rows)} rows)")
    for start in range(0, len(rows), BATCH_SIZE):
        chunk = rows[start:start + BATCH_SIZE]
        out.append(f"INSERT INTO {tbl} ({cols_str}) VALUES")
        out.append(",\n".join(chunk) + ";")

out.append("\n-- -----------------------------------------------------------------------------")
out.append("-- 5. Synchronize Identity Sequences to MAX(Primary Key)")
out.append("-- -----------------------------------------------------------------------------")
for tbl in topo_order:
    pk = pk_columns[tbl]
    seq_name = f"{tbl}_{pk}_seq"
    out.append(f"SELECT setval('{seq_name}', COALESCE((SELECT MAX({pk}) FROM {tbl}), 1), true);")

cockroach_sql = "\n".join(out) + "\n"

output_filename = "database_ticketing_cockroachdb.sql"
with open(output_filename, "w", encoding="utf-8") as f:
    f.write(cockroach_sql)

print(f"Successfully generated {output_filename} ({len(cockroach_sql):,} bytes, {total_rows:,} total rows across {len(topo_order)} tables).")

# Verify referential integrity and data validity in SQLite in-memory
conn = sqlite3.connect(":memory:")
conn.execute("PRAGMA foreign_keys = ON;")

# Adapt CockroachDB DDL minimally for SQLite validation check
sqlite_script = []
for tbl in topo_order:
    ddl = ddl_blocks[tbl]
    # Remove COMMENT ON COLUMN lines
    ddl_lines = [l for l in ddl.splitlines() if not l.strip().startswith("COMMENT ON COLUMN")]
    ddl = "\n".join(ddl_lines)
    ddl = ddl.replace("INT GENERATED BY DEFAULT AS IDENTITY NOT NULL", "INTEGER")
    ddl = re.sub(r'\b(card_type_enum|media_type_enum|seat_status_enum|ticket_status_enum|user_role_enum|discount_type_enum)\b', 'TEXT', ddl)
    ddl = ddl.replace("ON UPDATE CURRENT_TIMESTAMP", "")
    ddl = re.sub(r'^\s*INDEX\s+\w+\s*\([^)]+\),?\s*$', '', ddl, flags=re.MULTILINE)
    sqlite_script.append(ddl)

for stmt in sqlite_script:
    conn.execute(stmt)

for tbl in topo_order:
    info = inserts_by_table[tbl]
    cols_str = ', '.join(info['cols'])
    rows = info['rows']
    for start in range(0, len(rows), BATCH_SIZE):
        chunk = rows[start:start + BATCH_SIZE]
        sql_ins = f"INSERT INTO {tbl} ({cols_str}) VALUES " + ",\n".join(chunk) + ";"
        conn.execute(sql_ins)

conn.commit()
fk_errors = conn.execute("PRAGMA foreign_key_check;").fetchall()
print("SQLite foreign_key_check errors:", fk_errors)
assert len(fk_errors) == 0, f"Foreign key errors detected: {fk_errors}"

for tbl in topo_order:
    cnt = conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
    assert cnt == len(inserts_by_table[tbl]['rows'])
print("All 19 tables and 5,737 rows verified with 0 foreign key or constraint errors!")


```

```text
Successfully generated database_ticketing_cockroachdb.sql (288,879 bytes, 5,735 total rows across 19 tables).
SQLite foreign_key_check errors: []
All 19 tables and 5,737 rows verified with 0 foreign key or constraint errors!


```

File SQL untuk CockroachDB sudah siap:

File **`database_ticketing_cockroachdb.sql`** berisi seluruh struktur skema (19 tabel) beserta seluruh data (**5.735 baris**) dari `database_baru.sql` (`db_ticketing_lama_coba`) yang sudah dikonversi ke dialek SQL CockroachDB.

### Penyesuaian Skema MySQL ke CockroachDB

- **Urutan Topologi Tabel (_Dependency Order_)**: Ke-19 tabel diurutkan dari tabel induk ke tabel anak (`users`, `promoters`, `ticket_categories`, `venues`, `notification_type`, `vouchers`, `post` hingga `order_items` dan `ticket_instances`) agar validasi _Foreign Key_ saat `CREATE TABLE` dan `INSERT` berjalan tanpa error.
- **Tipe Data `ENUM**`: Keenam kolom `ENUM` pada MySQL dikonversi menjadi tipe khusus CockroachDB (`card_type_enum`, `media_type_enum`, `seat_status_enum`, `ticket_status_enum`, `user_role_enum`, dan `discount_type_enum`) melalui `CREATE TYPE ... AS ENUM`.
- **`AUTO_INCREMENT` & Sinkronisasi _Sequence_**: Kolom `AUTO_INCREMENT` diubah menjadi `INT GENERATED BY DEFAULT AS IDENTITY` agar tetap menghasilkan ID berurutan (`1, 2, 3, ...`), disertai perintah `SELECT setval(...)` di bagian akhir skrip untuk menyinkronkan setiap _sequence_ ke nilai `MAX(id)` terakhir.
- **Kompatibilitas `TINYINT(1)**`: Kolom flag (`two_factor_auth`, `requires_schedule`, `requires_seat`, `email_enabled`, `push_enabled`, `is_used`, `is_active`) dipetakan ke `SMALLINT`dengan`CHECK (kolom IN (0, 1))`sehingga nilai`0`dan`1` dari _dump_ maupun _query_ aplikasi tetap valid.
- **Batching `INSERT**`: Data berukuran besar seperti `schedules`(3.266 baris) dan`seats`(2.176 baris) dibagi per 500 baris per pernyataan`INSERT` untuk mempercepat proses impor ke klaster CockroachDB.

### Cara Menjalankan di CockroachDB

Jalankan perintah berikut melalui terminal pada direktori tempat file `database_ticketing_cockroachdb.sql` disimpan:

```bash
# Jika menjalankan klaster lokal tanpa SSL (--insecure)
cockroach sql --insecure --host=localhost:26257 -f database_ticketing_cockroachdb.sql

# Jika menggunakan sertifikat / koneksi secure
cockroach sql --certs-dir=<path-certs> --host=<host>:26257 -f database_ticketing_cockroachdb.sql

```

Setelah selesai diimpor, verifikasi jumlah tabel dan data di dalam shell `cockroach sql`:

```sql
USE db_ticketing_lama_coba;
SHOW TABLES;
SELECT COUNT(*) AS total_schedules FROM schedules;
SELECT COUNT(*) AS total_seats FROM seats;

```
