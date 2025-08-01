-- MySQL dump 10.13  Distrib 5.7.28, for Linux (x86_64)
--
-- Host: localhost    Database: tpc_h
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
-- Table structure for table `region`
--

DROP TABLE IF EXISTS `region`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `region` (
  `r_regionkey` INT NOT NULL,
  `r_name` CHAR(25) NOT NULL,
  `r_comment` VARCHAR(152) NOT NULL,
  PRIMARY KEY (`r_regionkey`),
  KEY `REGION_NAME_INDEX` (`r_name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `nation`
--

DROP TABLE IF EXISTS `nation`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `nation` (
  `n_nationkey` INT NOT NULL,
  `n_name` CHAR(25) NOT NULL,
  `n_regionkey` INT NOT NULL,
  `n_comment` VARCHAR(152) NOT NULL,
  PRIMARY KEY (`n_nationkey`),
  KEY `NATION_REGIONKEY_INDEX` (`n_regionkey`),
  CONSTRAINT `FK_nation_region` FOREIGN KEY (`n_regionkey`) REFERENCES `region` (`r_regionkey`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `supplier`
--

DROP TABLE IF EXISTS `supplier`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `supplier` (
  `s_suppkey` BIGINT NOT NULL,
  `s_name` CHAR(25) NOT NULL,
  `s_address` VARCHAR(40) NOT NULL,
  `s_nationkey` INT NOT NULL,
  `s_phone` CHAR(15) NOT NULL,
  `s_acctbal` DECIMAL(15,2) NOT NULL,
  `s_comment` VARCHAR(101) NOT NULL,
  PRIMARY KEY (`s_suppkey`),
  KEY `SUPPLIER_NATIONKEY_INDEX` (`s_nationkey`),
  CONSTRAINT `FK_supplier_nation` FOREIGN KEY (`s_nationkey`) REFERENCES `nation` (`n_nationkey`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `customer`
--

DROP TABLE IF EXISTS `customer`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `customer` (
  `c_custkey` BIGINT NOT NULL,
  `c_name` VARCHAR(25) NOT NULL,
  `c_address` VARCHAR(40) NOT NULL,
  `c_nationkey` INT NOT NULL,
  `c_phone` CHAR(15) NOT NULL,
  `c_acctbal` DECIMAL(15,2) NOT NULL,
  `c_mktsegment` CHAR(10) NOT NULL,
  `c_comment` VARCHAR(117) NOT NULL,
  PRIMARY KEY (`c_custkey`),
  KEY `CUSTOMER_NATIONKEY_INDEX` (`c_nationkey`),
  CONSTRAINT `FK_customer_nation` FOREIGN KEY (`c_nationkey`) REFERENCES `nation` (`n_nationkey`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `part`
--

DROP TABLE IF EXISTS `part`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `part` (
  `p_partkey` BIGINT NOT NULL,
  `p_name` VARCHAR(55) NOT NULL,
  `p_mfgr` CHAR(25) NOT NULL,
  `p_brand` CHAR(10) NOT NULL,
  `p_type` VARCHAR(25) NOT NULL,
  `p_size` INT NOT NULL,
  `p_container` CHAR(10) NOT NULL,
  `p_retailprice` DECIMAL(15,2) NOT NULL,
  `p_comment` VARCHAR(23) NOT NULL,
  PRIMARY KEY (`p_partkey`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `partsupp`
--

DROP TABLE IF EXISTS `partsupp`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `partsupp` (
  `ps_partkey` BIGINT NOT NULL,
  `ps_suppkey` BIGINT NOT NULL,
  `ps_availqty` INT NOT NULL,
  `ps_supplycost` DECIMAL(15,2) NOT NULL,
  `ps_comment` VARCHAR(199) NOT NULL,
  PRIMARY KEY (`ps_partkey`, `ps_suppkey`),
  KEY `PARTSUPP_SUPPKEY_INDEX` (`ps_suppkey`),
  CONSTRAINT `FK_partsupp_part` FOREIGN KEY (`ps_partkey`) REFERENCES `part` (`p_partkey`),
  CONSTRAINT `FK_partsupp_supplier` FOREIGN KEY (`ps_suppkey`) REFERENCES `supplier` (`s_suppkey`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `orders`
--

DROP TABLE IF EXISTS `orders`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `orders` (
  `o_orderkey` BIGINT NOT NULL,
  `o_custkey` BIGINT NOT NULL,
  `o_orderstatus` CHAR(1) NOT NULL,
  `o_totalprice` DECIMAL(15,2) NOT NULL,
  `o_orderdate` DATE NOT NULL,
  `o_orderpriority` CHAR(15) NOT NULL,
  `o_clerk` CHAR(15) NOT NULL,
  `o_shippriority` INT NOT NULL,
  `o_comment` VARCHAR(79) NOT NULL,
  PRIMARY KEY (`o_orderkey`),
  KEY `ORDERS_CUSTKEY_INDEX` (`o_custkey`),
  CONSTRAINT `FK_orders_customer` FOREIGN KEY (`o_custkey`) REFERENCES `customer` (`c_custkey`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `lineitem`
--

DROP TABLE IF EXISTS `lineitem`;
/*!40101 SET @saved_cs_client = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `lineitem` (
  `l_orderkey` BIGINT NOT NULL,
  `l_partkey` BIGINT NOT NULL,
  `l_suppkey` BIGINT NOT NULL,
  `l_linenumber` INT NOT NULL,
  `l_quantity` DECIMAL(15,2) NOT NULL,
  `l_extendedprice` DECIMAL(15,2) NOT NULL,
  `l_discount` DECIMAL(15,2) NOT NULL,
  `l_tax` DECIMAL(15,2) NOT NULL,
  `l_returnflag` CHAR(1) NOT NULL,
  `l_linestatus` CHAR(1) NOT NULL,
  `l_shipdate` DATE NOT NULL,
  `l_commitdate` DATE NOT NULL,
  `l_receiptdate` DATE NOT NULL,
  `l_shipinstruct` CHAR(25) NOT NULL,
  `l_shipmode` CHAR(10) NOT NULL,
  `l_comment` VARCHAR(44) NOT NULL,
  PRIMARY KEY (`l_orderkey`, `l_linenumber`),
  KEY `LINEITEM_PARTSUPP_INDEX` (`l_partkey`, `l_suppkey`),
  KEY `LINEITEM_ORDERKEY_INDEX` (`l_orderkey`),
  CONSTRAINT `FK_lineitem_order` FOREIGN KEY (`l_orderkey`) REFERENCES `orders` (`o_orderkey`),
  CONSTRAINT `FK_lineitem_partsupp` FOREIGN KEY (`l_partkey`, `l_suppkey`) REFERENCES `partsupp` (`ps_partkey`, `ps_suppkey`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
/*!40101 SET character_set_client = @saved_cs_client */;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;