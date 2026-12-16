-- Run once on a database created from the old BucketList.sql.
-- The app now stores password hashes (about 160 characters), which the old
-- VARCHAR(45) column and VARCHAR(20) procedure parameters would cut off.
-- Existing plain-text passwords keep working; new sign-ups are hashed.

USE BucketList;

ALTER TABLE tbl_user
  MODIFY `user_username` VARCHAR(255) NULL,
  MODIFY `user_password` VARCHAR(255) NULL;

DROP PROCEDURE IF EXISTS `sp_createUser`;
DROP PROCEDURE IF EXISTS `sp_validateLogin`;

DELIMITER $$
CREATE PROCEDURE `sp_createUser`(
    IN p_name VARCHAR(45),
    IN p_username VARCHAR(255),
    IN p_password VARCHAR(255)
)
BEGIN
    if ( select exists (select 1 from tbl_user where user_username = p_username) ) THEN
        select 'Username Exists !!';
    ELSE
        insert into tbl_user (user_name, user_username, user_password)
        values (p_name, p_username, p_password);
    END IF;
END$$

CREATE PROCEDURE `sp_validateLogin`(
    IN p_username VARCHAR(255)
)
BEGIN
    select * from tbl_user where user_username = p_username;
END$$
DELIMITER ;
