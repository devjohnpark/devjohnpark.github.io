-- member
select m1_0.member_id,m1_0.created_at,m1_0.last_login_at,m1_0.location_opt_in,m1_0.location_opt_in_at,m1_0.location_withdrawn_at,m1_0.nickname,m1_0.notification_opt_in,m1_0.notification_opt_in_at,m1_0.notification_withdrawn_at,m1_0.profile_image_url,m1_0.provider_user_id,m1_0.refresh_token_expires_at,m1_0.refresh_token_hash,m1_0.status,m1_0.suspended_at,m1_0.suspended_until,m1_0.suspension_reason,m1_0.updated_at,m1_0.withdrawn_at from member m1_0 where m1_0.member_id=30000001;

-- member_profile
select mp1_0.member_profile_id,mp1_0.age_group,mp1_0.created_at,mp1_0.gender,mp1_0.latitude,mp1_0.location_nickname,mp1_0.longitude,mp1_0.member_id,mp1_0.onboarding_completed_at,mp1_0.road_address,mp1_0.updated_at from member_profile mp1_0 where mp1_0.member_id=30000001;

-- feed_filter
select ff1_0.member_id,ff1_0.sort_type from feed_filter ff1_0 where ff1_0.member_id=30000001;

-- feed_filter_category
select ffc1_0.category_code from feed_filter_category ffc1_0 where ffc1_0.member_id=30000001 order by ffc1_0.category_code;

-- wish
select sl1_0.category_code,count(*) from swipe_log sl1_0 where sl1_0.member_id=30012001 and sl1_0.business_date between '2026-11-19' and '2026-12-18' and sl1_0.action='WISH' group by sl1_0.category_code;

-- candidate_center
select ac1_0.business_date,ac1_0.campaign_id,ac1_0.campaign_created_at,ac1_0.campaign_state,ac1_0.category_code,ac1_0.discount_menu_name,ac1_0.discount_target_type,ac1_0.discount_type,ac1_0.discount_value,ac1_0.issue_quantity,ac1_0.latitude,ac1_0.longitude,ac1_0.new_priority_until,ac1_0.reserved_amount,ac1_0.sold_out_at,ac1_0.store_id,ac1_0.store_image_url,ac1_0.store_name,ac1_0.target_age_groups,ac1_0.target_gender,ac1_0.target_radius,ac1_0.unit_price,ac1_0.usable_end_time,ac1_0.usable_start_time from ad_candidate ac1_0 where ac1_0.business_date='2026-12-18' and ac1_0.campaign_state='SERVABLE' and ac1_0.sold_out_at is null and ac1_0.latitude between 37.51133398181377 and 37.60126601818623 and ac1_0.longitude between 126.86524451449665 and 126.97875548550334;

-- candidate_edge
select ac1_0.business_date,ac1_0.campaign_id,ac1_0.campaign_created_at,ac1_0.campaign_state,ac1_0.category_code,ac1_0.discount_menu_name,ac1_0.discount_target_type,ac1_0.discount_type,ac1_0.discount_value,ac1_0.issue_quantity,ac1_0.latitude,ac1_0.longitude,ac1_0.new_priority_until,ac1_0.reserved_amount,ac1_0.sold_out_at,ac1_0.store_id,ac1_0.store_image_url,ac1_0.store_name,ac1_0.target_age_groups,ac1_0.target_gender,ac1_0.target_radius,ac1_0.unit_price,ac1_0.usable_end_time,ac1_0.usable_start_time from ad_candidate ac1_0 where ac1_0.business_date='2026-12-18' and ac1_0.campaign_state='SERVABLE' and ac1_0.sold_out_at is null and ac1_0.latitude between 37.538361008840795 and 37.628293045213255 and ac1_0.longitude between 126.89931479149169 and 127.01286702669012;
