-- MySQL dump 10.13  Distrib 5.7.28, for Linux (x86_64)
--
-- Host: localhost    Database: tpc_ds
-- ------------------------------------------------------
-- Server version	5.7.25-log

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Table structure for table `call_center`
--
DROP TABLE IF EXISTS `call_center`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `call_center` (
  `cc_call_center_sk` BIGINT NOT NULL,
  `cc_call_center_id` CHAR(16) NOT NULL,
  `cc_rec_start_date` DATE DEFAULT NULL,
  `cc_rec_end_date` DATE DEFAULT NULL,
  `cc_closed_date_sk` BIGINT DEFAULT NULL,
  `cc_open_date_sk` BIGINT DEFAULT NULL,
  `cc_name` VARCHAR(50) DEFAULT NULL,
  `cc_class` VARCHAR(50) DEFAULT NULL,
  `cc_employees` INT DEFAULT NULL,
  `cc_sq_ft` INT DEFAULT NULL,
  `cc_hours` CHAR(20) DEFAULT NULL,
  `cc_manager` VARCHAR(40) DEFAULT NULL,
  `cc_mkt_id` INT DEFAULT NULL,
  `cc_mkt_class` CHAR(50) DEFAULT NULL,
  `cc_mkt_desc` VARCHAR(100) DEFAULT NULL,
  `cc_market_manager` VARCHAR(40) DEFAULT NULL,
  `cc_division` INT DEFAULT NULL,
  `cc_division_name` VARCHAR(50) DEFAULT NULL,
  `cc_company` INT DEFAULT NULL,
  `cc_company_name` CHAR(50) DEFAULT NULL,
  `cc_street_number` CHAR(10) DEFAULT NULL,
  `cc_street_name` VARCHAR(60) DEFAULT NULL,
  `cc_street_type` CHAR(15) DEFAULT NULL,
  `cc_suite_number` CHAR(10) DEFAULT NULL,
  `cc_city` VARCHAR(60) DEFAULT NULL,
  `cc_county` VARCHAR(30) DEFAULT NULL,
  `cc_state` CHAR(2) DEFAULT NULL,
  `cc_zip` CHAR(10) DEFAULT NULL,
  `cc_country` VARCHAR(20) DEFAULT NULL,
  `cc_gmt_offset` DECIMAL(5,2) DEFAULT NULL,
  `cc_tax_percentage` DECIMAL(5,2) DEFAULT NULL,
  PRIMARY KEY (`cc_call_center_sk`),
  KEY `CALL_CENTER_OPEN_DATE_IDX` (`cc_open_date_sk`),
  KEY `CALL_CENTER_CLOSED_DATE_IDX` (`cc_closed_date_sk`),
  CONSTRAINT `FK_call_center_open_date` FOREIGN KEY (`cc_open_date_sk`) REFERENCES `date_dim` (`d_date_sk`),
  CONSTRAINT `FK_call_center_closed_date` FOREIGN KEY (`cc_closed_date_sk`) REFERENCES `date_dim` (`d_date_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `catalog_page`
--
DROP TABLE IF EXISTS `catalog_page`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `catalog_page` (
  `cp_catalog_page_sk` BIGINT NOT NULL,
  `cp_catalog_page_id` CHAR(16) NOT NULL,
  `cp_start_date_sk` BIGINT DEFAULT NULL,
  `cp_end_date_sk` BIGINT DEFAULT NULL,
  `cp_department` VARCHAR(50) DEFAULT NULL,
  `cp_catalog_number` INT DEFAULT NULL,
  `cp_catalog_page_number` INT DEFAULT NULL,
  `cp_description` VARCHAR(100) DEFAULT NULL,
  `cp_type` VARCHAR(100) DEFAULT NULL,
  PRIMARY KEY (`cp_catalog_page_sk`),
  KEY `CATALOG_PAGE_START_DATE_IDX` (`cp_start_date_sk`),
  KEY `CATALOG_PAGE_END_DATE_IDX` (`cp_end_date_sk`),
  CONSTRAINT `FK_catalog_page_start_date` FOREIGN KEY (`cp_start_date_sk`) REFERENCES `date_dim` (`d_date_sk`),
  CONSTRAINT `FK_catalog_page_end_date` FOREIGN KEY (`cp_end_date_sk`) REFERENCES `date_dim` (`d_date_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `catalog_returns`
--
DROP TABLE IF EXISTS `catalog_returns`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `catalog_returns` (
  `cr_returned_date_sk` BIGINT DEFAULT NULL,
  `cr_returned_time_sk` BIGINT DEFAULT NULL,
  `cr_item_sk` BIGINT NOT NULL,
  `cr_refunded_customer_sk` BIGINT DEFAULT NULL,
  `cr_refunded_cdemo_sk` BIGINT DEFAULT NULL,
  `cr_refunded_hdemo_sk` BIGINT DEFAULT NULL,
  `cr_refunded_addr_sk` BIGINT DEFAULT NULL,
  `cr_call_center_sk` BIGINT DEFAULT NULL,
  `cr_catalog_page_sk` BIGINT DEFAULT NULL,
  `cr_ship_mode_sk` BIGINT DEFAULT NULL,
  `cr_warehouse_sk` BIGINT DEFAULT NULL,
  `cr_reason_sk` BIGINT DEFAULT NULL,
  `cr_order_number` BIGINT NOT NULL,
  `cr_return_quantity` INT DEFAULT NULL,
  `cr_return_amount` DECIMAL(7,2) DEFAULT NULL,
  `cr_return_tax` DECIMAL(7,2) DEFAULT NULL,
  `cr_return_amt_inc_tax` DECIMAL(7,2) DEFAULT NULL,
  `cr_fee` DECIMAL(7,2) DEFAULT NULL,
  `cr_return_ship_cost` DECIMAL(7,2) DEFAULT NULL,
  `cr_refunded_cash` DECIMAL(7,2) DEFAULT NULL,
  `cr_reversed_charge` DECIMAL(7,2) DEFAULT NULL,
  `cr_store_credit` DECIMAL(7,2) DEFAULT NULL,
  `cr_net_loss` DECIMAL(7,2) DEFAULT NULL,
  PRIMARY KEY (`cr_item_sk`, `cr_order_number`),
  KEY `CATALOG_RETURNS_DATE_IDX` (`cr_returned_date_sk`),
  KEY `CATALOG_RETURNS_TIME_IDX` (`cr_returned_time_sk`),
  KEY `CATALOG_RETURNS_CUSTOMER_IDX` (`cr_refunded_customer_sk`),
  CONSTRAINT `FK_catalog_returns_date` FOREIGN KEY (`cr_returned_date_sk`) REFERENCES `date_dim` (`d_date_sk`),
  CONSTRAINT `FK_catalog_returns_time` FOREIGN KEY (`cr_returned_time_sk`) REFERENCES `time_dim` (`t_time_sk`),
  CONSTRAINT `FK_catalog_returns_customer` FOREIGN KEY (`cr_refunded_customer_sk`) REFERENCES `customer` (`c_customer_sk`),
  CONSTRAINT `FK_catalog_returns_cdemo` FOREIGN KEY (`cr_refunded_cdemo_sk`) REFERENCES `customer_demographics` (`cd_demo_sk`),
  CONSTRAINT `FK_catalog_returns_hdemo` FOREIGN KEY (`cr_refunded_hdemo_sk`) REFERENCES `household_demographics` (`hd_demo_sk`),
  CONSTRAINT `FK_catalog_returns_addr` FOREIGN KEY (`cr_refunded_addr_sk`) REFERENCES `customer_address` (`ca_address_sk`),
  CONSTRAINT `FK_catalog_returns_call_center` FOREIGN KEY (`cr_call_center_sk`) REFERENCES `call_center` (`cc_call_center_sk`),
  CONSTRAINT `FK_catalog_returns_page` FOREIGN KEY (`cr_catalog_page_sk`) REFERENCES `catalog_page` (`cp_catalog_page_sk`),
  CONSTRAINT `FK_catalog_returns_ship_mode` FOREIGN KEY (`cr_ship_mode_sk`) REFERENCES `ship_mode` (`sm_ship_mode_sk`),
  CONSTRAINT `FK_catalog_returns_warehouse` FOREIGN KEY (`cr_warehouse_sk`) REFERENCES `warehouse` (`w_warehouse_sk`),
  CONSTRAINT `FK_catalog_returns_reason` FOREIGN KEY (`cr_reason_sk`) REFERENCES `reason` (`r_reason_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `catalog_sales`
--
DROP TABLE IF EXISTS `catalog_sales`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `catalog_sales` (
  `cs_sold_date_sk` BIGINT DEFAULT NULL,
  `cs_sold_time_sk` BIGINT DEFAULT NULL,
  `cs_ship_date_sk` BIGINT DEFAULT NULL,
  `cs_bill_customer_sk` BIGINT DEFAULT NULL,
  `cs_bill_cdemo_sk` BIGINT DEFAULT NULL,
  `cs_bill_hdemo_sk` BIGINT DEFAULT NULL,
  `cs_bill_addr_sk` BIGINT DEFAULT NULL,
  `cs_ship_customer_sk` BIGINT DEFAULT NULL,
  `cs_ship_cdemo_sk` BIGINT DEFAULT NULL,
  `cs_ship_hdemo_sk` BIGINT DEFAULT NULL,
  `cs_ship_addr_sk` BIGINT DEFAULT NULL,
  `cs_call_center_sk` BIGINT DEFAULT NULL,
  `cs_catalog_page_sk` BIGINT DEFAULT NULL,
  `cs_ship_mode_sk` BIGINT DEFAULT NULL,
  `cs_warehouse_sk` BIGINT DEFAULT NULL,
  `cs_item_sk` BIGINT NOT NULL,
  `cs_promo_sk` BIGINT DEFAULT NULL,
  `cs_order_number` BIGINT NOT NULL,
  `cs_quantity` INT DEFAULT NULL,
  `cs_wholesale_cost` DECIMAL(7,2) DEFAULT NULL,
  `cs_list_price` DECIMAL(7,2) DEFAULT NULL,
  `cs_sales_price` DECIMAL(7,2) DEFAULT NULL,
  `cs_ext_discount_amt` DECIMAL(7,2) DEFAULT NULL,
  `cs_ext_sales_price` DECIMAL(7,2) DEFAULT NULL,
  `cs_ext_wholesale_cost` DECIMAL(7,2) DEFAULT NULL,
  `cs_ext_list_price` DECIMAL(7,2) DEFAULT NULL,
  `cs_ext_tax` DECIMAL(7,2) DEFAULT NULL,
  `cs_coupon_amt` DECIMAL(7,2) DEFAULT NULL,
  `cs_ext_ship_cost` DECIMAL(7,2) DEFAULT NULL,
  `cs_net_paid` DECIMAL(7,2) DEFAULT NULL,
  `cs_net_paid_inc_tax` DECIMAL(7,2) DEFAULT NULL,
  `cs_net_paid_inc_ship` DECIMAL(7,2) DEFAULT NULL,
  `cs_net_paid_inc_ship_tax` DECIMAL(7,2) DEFAULT NULL,
  `cs_net_profit` DECIMAL(7,2) DEFAULT NULL,
  PRIMARY KEY (`cs_item_sk`, `cs_order_number`),
  KEY `CATALOG_SALES_SOLD_DATE_IDX` (`cs_sold_date_sk`),
  KEY `CATALOG_SALES_SHIP_DATE_IDX` (`cs_ship_date_sk`),
  KEY `CATALOG_SALES_BILL_CUSTOMER_IDX` (`cs_bill_customer_sk`),
  CONSTRAINT `FK_catalog_sales_sold_date` FOREIGN KEY (`cs_sold_date_sk`) REFERENCES `date_dim` (`d_date_sk`),
  CONSTRAINT `FK_catalog_sales_ship_date` FOREIGN KEY (`cs_ship_date_sk`) REFERENCES `date_dim` (`d_date_sk`),
  CONSTRAINT `FK_catalog_sales_bill_customer` FOREIGN KEY (`cs_bill_customer_sk`) REFERENCES `customer` (`c_customer_sk`),
  CONSTRAINT `FK_catalog_sales_bill_cdemo` FOREIGN KEY (`cs_bill_cdemo_sk`) REFERENCES `customer_demographics` (`cd_demo_sk`),
  CONSTRAINT `FK_catalog_sales_bill_hdemo` FOREIGN KEY (`cs_bill_hdemo_sk`) REFERENCES `household_demographics` (`hd_demo_sk`),
  CONSTRAINT `FK_catalog_sales_bill_addr` FOREIGN KEY (`cs_bill_addr_sk`) REFERENCES `customer_address` (`ca_address_sk`),
  CONSTRAINT `FK_catalog_sales_ship_customer` FOREIGN KEY (`cs_ship_customer_sk`) REFERENCES `customer` (`c_customer_sk`),
  CONSTRAINT `FK_catalog_sales_ship_cdemo` FOREIGN KEY (`cs_ship_cdemo_sk`) REFERENCES `customer_demographics` (`cd_demo_sk`),
  CONSTRAINT `FK_catalog_sales_ship_hdemo` FOREIGN KEY (`cs_ship_hdemo_sk`) REFERENCES `household_demographics` (`hd_demo_sk`),
  CONSTRAINT `FK_catalog_sales_ship_addr` FOREIGN KEY (`cs_ship_addr_sk`) REFERENCES `customer_address` (`ca_address_sk`),
  CONSTRAINT `FK_catalog_sales_call_center` FOREIGN KEY (`cs_call_center_sk`) REFERENCES `call_center` (`cc_call_center_sk`),
  CONSTRAINT `FK_catalog_sales_page` FOREIGN KEY (`cs_catalog_page_sk`) REFERENCES `catalog_page` (`cp_catalog_page_sk`),
  CONSTRAINT `FK_catalog_sales_ship_mode` FOREIGN KEY (`cs_ship_mode_sk`) REFERENCES `ship_mode` (`sm_ship_mode_sk`),
  CONSTRAINT `FK_catalog_sales_warehouse` FOREIGN KEY (`cs_warehouse_sk`) REFERENCES `warehouse` (`w_warehouse_sk`),
  CONSTRAINT `FK_catalog_sales_promo` FOREIGN KEY (`cs_promo_sk`) REFERENCES `promotion` (`p_promo_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `customer`
--
DROP TABLE IF EXISTS `customer`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `customer` (
  `c_customer_sk` BIGINT NOT NULL,
  `c_customer_id` CHAR(16) NOT NULL,
  `c_current_cdemo_sk` BIGINT DEFAULT NULL,
  `c_current_hdemo_sk` BIGINT DEFAULT NULL,
  `c_current_addr_sk` BIGINT DEFAULT NULL,
  `c_first_shipto_date_sk` BIGINT DEFAULT NULL,
  `c_first_sales_date_sk` BIGINT DEFAULT NULL,
  `c_salutation` CHAR(10) DEFAULT NULL,
  `c_first_name` CHAR(20) DEFAULT NULL,
  `c_last_name` CHAR(30) DEFAULT NULL,
  `c_preferred_cust_flag` CHAR(1) DEFAULT NULL,
  `c_birth_day` INT DEFAULT NULL,
  `c_birth_month` INT DEFAULT NULL,
  `c_birth_year` INT DEFAULT NULL,
  `c_birth_country` VARCHAR(20) DEFAULT NULL,
  `c_login` CHAR(13) DEFAULT NULL,
  `c_email_address` CHAR(50) DEFAULT NULL,
  `c_last_review_date_sk` BIGINT DEFAULT NULL,
  PRIMARY KEY (`c_customer_sk`),
  KEY `CUSTOMER_CDEMO_IDX` (`c_current_cdemo_sk`),
  KEY `CUSTOMER_HDEMO_IDX` (`c_current_hdemo_sk`),
  KEY `CUSTOMER_ADDR_IDX` (`c_current_addr_sk`),
  CONSTRAINT `FK_customer_cdemo` FOREIGN KEY (`c_current_cdemo_sk`) REFERENCES `customer_demographics` (`cd_demo_sk`),
  CONSTRAINT `FK_customer_hdemo` FOREIGN KEY (`c_current_hdemo_sk`) REFERENCES `household_demographics` (`hd_demo_sk`),
  CONSTRAINT `FK_customer_addr` FOREIGN KEY (`c_current_addr_sk`) REFERENCES `customer_address` (`ca_address_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `customer_address`
--
DROP TABLE IF EXISTS `customer_address`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `customer_address` (
  `ca_address_sk` BIGINT NOT NULL,
  `ca_address_id` CHAR(16) NOT NULL,
  `ca_street_number` CHAR(10) DEFAULT NULL,
  `ca_street_name` VARCHAR(60) DEFAULT NULL,
  `ca_street_type` CHAR(15) DEFAULT NULL,
  `ca_suite_number` CHAR(10) DEFAULT NULL,
  `ca_city` VARCHAR(60) DEFAULT NULL,
  `ca_county` VARCHAR(30) DEFAULT NULL,
  `ca_state` CHAR(2) DEFAULT NULL,
  `ca_zip` CHAR(10) DEFAULT NULL,
  `ca_country` VARCHAR(20) DEFAULT NULL,
  `ca_gmt_offset` DECIMAL(5,2) DEFAULT NULL,
  `ca_location_type` CHAR(20) DEFAULT NULL,
  PRIMARY KEY (`ca_address_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `customer_demographics`
--
DROP TABLE IF EXISTS `customer_demographics`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `customer_demographics` (
  `cd_demo_sk` BIGINT NOT NULL,
  `cd_gender` CHAR(1) DEFAULT NULL,
  `cd_marital_status` CHAR(1) DEFAULT NULL,
  `cd_education_status` CHAR(20) DEFAULT NULL,
  `cd_purchase_estimate` INT DEFAULT NULL,
  `cd_credit_rating` CHAR(10) DEFAULT NULL,
  `cd_dep_count` INT DEFAULT NULL,
  `cd_dep_employed_count` INT DEFAULT NULL,
  `cd_dep_college_count` INT DEFAULT NULL,
  PRIMARY KEY (`cd_demo_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `date_dim`
--
DROP TABLE IF EXISTS `date_dim`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `date_dim` (
  `d_date_sk` BIGINT NOT NULL,
  `d_date_id` CHAR(16) NOT NULL,
  `d_date` DATE DEFAULT NULL,
  `d_month_seq` INT DEFAULT NULL,
  `d_week_seq` INT DEFAULT NULL,
  `d_quarter_seq` INT DEFAULT NULL,
  `d_year` INT DEFAULT NULL,
  `d_dow` INT DEFAULT NULL,
  `d_moy` INT DEFAULT NULL,
  `d_dom` INT DEFAULT NULL,
  `d_qoy` INT DEFAULT NULL,
  `d_fy_year` INT DEFAULT NULL,
  `d_fy_quarter_seq` INT DEFAULT NULL,
  `d_fy_week_seq` INT DEFAULT NULL,
  `d_day_name` CHAR(9) DEFAULT NULL,
  `d_quarter_name` CHAR(6) DEFAULT NULL,
  `d_holiday` CHAR(1) DEFAULT NULL,
  `d_weekend` CHAR(1) DEFAULT NULL,
  `d_following_holiday` CHAR(1) DEFAULT NULL,
  `d_first_dom` INT DEFAULT NULL,
  `d_last_dom` INT DEFAULT NULL,
  `d_same_day_ly` INT DEFAULT NULL,
  `d_same_day_lq` INT DEFAULT NULL,
  `d_current_day` CHAR(1) DEFAULT NULL,
  `d_current_week` CHAR(1) DEFAULT NULL,
  `d_current_month` CHAR(1) DEFAULT NULL,
  `d_current_quarter` CHAR(1) DEFAULT NULL,
  `d_current_year` CHAR(1) DEFAULT NULL,
  PRIMARY KEY (`d_date_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `household_demographics`
--
DROP TABLE IF EXISTS `household_demographics`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `household_demographics` (
  `hd_demo_sk` BIGINT NOT NULL,
  `hd_income_band_sk` BIGINT DEFAULT NULL,
  `hd_buy_potential` CHAR(15) DEFAULT NULL,
  `hd_dep_count` INT DEFAULT NULL,
  `hd_vehicle_count` INT DEFAULT NULL,
  PRIMARY KEY (`hd_demo_sk`),
  KEY `HOUSEHOLD_DEMO_INCOME_IDX` (`hd_income_band_sk`),
  CONSTRAINT `FK_household_demo_income` FOREIGN KEY (`hd_income_band_sk`) REFERENCES `income_band` (`ib_income_band_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `income_band`
--
DROP TABLE IF EXISTS `income_band`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `income_band` (
  `ib_income_band_sk` BIGINT NOT NULL,
  `ib_lower_bound` INT DEFAULT NULL,
  `ib_upper_bound` INT DEFAULT NULL,
  PRIMARY KEY (`ib_income_band_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `inventory`
--
DROP TABLE IF EXISTS `inventory`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `inventory` (
  `inv_date_sk` BIGINT NOT NULL,
  `inv_item_sk` BIGINT NOT NULL,
  `inv_warehouse_sk` BIGINT NOT NULL,
  `inv_quantity_on_hand` INT DEFAULT NULL,
  PRIMARY KEY (`inv_date_sk`, `inv_item_sk`, `inv_warehouse_sk`),
  KEY `INVENTORY_ITEM_IDX` (`inv_item_sk`),
  KEY `INVENTORY_WAREHOUSE_IDX` (`inv_warehouse_sk`),
  CONSTRAINT `FK_inventory_date` FOREIGN KEY (`inv_date_sk`) REFERENCES `date_dim` (`d_date_sk`),
  CONSTRAINT `FK_inventory_item` FOREIGN KEY (`inv_item_sk`) REFERENCES `item` (`i_item_sk`),
  CONSTRAINT `FK_inventory_warehouse` FOREIGN KEY (`inv_warehouse_sk`) REFERENCES `warehouse` (`w_warehouse_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `item`
--
DROP TABLE IF EXISTS `item`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `item` (
  `i_item_sk` BIGINT NOT NULL,
  `i_item_id` CHAR(16) NOT NULL,
  `i_rec_start_date` DATE DEFAULT NULL,
  `i_rec_end_date` DATE DEFAULT NULL,
  `i_item_desc` VARCHAR(200) DEFAULT NULL,
  `i_current_price` DECIMAL(7,2) DEFAULT NULL,
  `i_wholesale_cost` DECIMAL(7,2) DEFAULT NULL,
  `i_brand_id` INT DEFAULT NULL,
  `i_brand` CHAR(50) DEFAULT NULL,
  `i_class_id` INT DEFAULT NULL,
  `i_class` CHAR(50) DEFAULT NULL,
  `i_category_id` INT DEFAULT NULL,
  `i_category` CHAR(50) DEFAULT NULL,
  `i_manufact_id` INT DEFAULT NULL,
  `i_manufact` CHAR(50) DEFAULT NULL,
  `i_size` CHAR(20) DEFAULT NULL,
  `i_formulation` CHAR(20) DEFAULT NULL,
  `i_color` CHAR(20) DEFAULT NULL,
  `i_units` CHAR(10) DEFAULT NULL,
  `i_container` CHAR(10) DEFAULT NULL,
  `i_manager_id` INT DEFAULT NULL,
  `i_product_name` CHAR(50) DEFAULT NULL,
  PRIMARY KEY (`i_item_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `promotion`
--
DROP TABLE IF EXISTS `promotion`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `promotion` (
  `p_promo_sk` BIGINT NOT NULL,
  `p_promo_id` CHAR(16) NOT NULL,
  `p_start_date_sk` BIGINT DEFAULT NULL,
  `p_end_date_sk` BIGINT DEFAULT NULL,
  `p_item_sk` BIGINT DEFAULT NULL,
  `p_cost` DECIMAL(15,2) DEFAULT NULL,
  `p_response_target` INT DEFAULT NULL,
  `p_promo_name` CHAR(50) DEFAULT NULL,
  `p_channel_dmail` CHAR(1) DEFAULT NULL,
  `p_channel_email` CHAR(1) DEFAULT NULL,
  `p_channel_catalog` CHAR(1) DEFAULT NULL,
  `p_channel_tv` CHAR(1) DEFAULT NULL,
  `p_channel_radio` CHAR(1) DEFAULT NULL,
  `p_channel_press` CHAR(1) DEFAULT NULL,
  `p_channel_event` CHAR(1) DEFAULT NULL,
  `p_channel_demo` CHAR(1) DEFAULT NULL,
  `p_channel_details` VARCHAR(100) DEFAULT NULL,
  `p_purpose` CHAR(15) DEFAULT NULL,
  `p_discount_active` CHAR(1) DEFAULT NULL,
  PRIMARY KEY (`p_promo_sk`),
  KEY `PROMOTION_START_DATE_IDX` (`p_start_date_sk`),
  KEY `PROMOTION_END_DATE_IDX` (`p_end_date_sk`),
  KEY `PROMOTION_ITEM_IDX` (`p_item_sk`),
  CONSTRAINT `FK_promotion_start_date` FOREIGN KEY (`p_start_date_sk`) REFERENCES `date_dim` (`d_date_sk`),
  CONSTRAINT `FK_promotion_end_date` FOREIGN KEY (`p_end_date_sk`) REFERENCES `date_dim` (`d_date_sk`),
  CONSTRAINT `FK_promotion_item` FOREIGN KEY (`p_item_sk`) REFERENCES `item` (`i_item_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `reason`
--
DROP TABLE IF EXISTS `reason`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `reason` (
  `r_reason_sk` BIGINT NOT NULL,
  `r_reason_id` CHAR(16) NOT NULL,
  `r_reason_desc` CHAR(100) DEFAULT NULL,
  PRIMARY KEY (`r_reason_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `ship_mode`
--
DROP TABLE IF EXISTS `ship_mode`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `ship_mode` (
  `sm_ship_mode_sk` BIGINT NOT NULL,
  `sm_ship_mode_id` CHAR(16) NOT NULL,
  `sm_type` CHAR(30) DEFAULT NULL,
  `sm_code` CHAR(10) DEFAULT NULL,
  `sm_carrier` CHAR(20) DEFAULT NULL,
  `sm_contract` CHAR(20) DEFAULT NULL,
  PRIMARY KEY (`sm_ship_mode_sk`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `store`
--
DROP TABLE IF EXISTS `store`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `store` (
  `s_store_sk` BIGINT NOT NULL,
  `s_store_id` CHAR(16) NOT NULL,
  `