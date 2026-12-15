-- q4_category current
EXPLAIN ANALYZE
select sl1_0.category_code, count(*) from swipe_log sl1_0 where sl1_0.member_id=30012001 and sl1_0.business_date between '2026-11-16' and '2026-12-15' and sl1_0.action='WISH' group by sl1_0.category_code;

-- q4_category excluded
EXPLAIN ANALYZE
select sl1_0.category_code, count(*) from swipe_log sl1_0 IGNORE INDEX (idx_swipe_member_date) where sl1_0.member_id=30012001 and sl1_0.business_date between '2026-11-16' and '2026-12-15' and sl1_0.action='WISH' group by sl1_0.category_code;

-- q8_wish_one current
EXPLAIN ANALYZE
select w1_0.wishlist_id, w1_0.campaign_ended_at, w1_0.campaign_id, w1_0.created_at, w1_0.member_id, w1_0.serve_id, w1_0.store_id, w1_0.updated_at from wishlist w1_0 where w1_0.member_id=30012001 and w1_0.campaign_id=30000040;

-- q8_wish_one excluded
EXPLAIN ANALYZE
select w1_0.wishlist_id, w1_0.campaign_ended_at, w1_0.campaign_id, w1_0.created_at, w1_0.member_id, w1_0.serve_id, w1_0.store_id, w1_0.updated_at from wishlist w1_0 IGNORE INDEX (uk_wishlist_member_campaign) where w1_0.member_id=30012001 and w1_0.campaign_id=30000040;
