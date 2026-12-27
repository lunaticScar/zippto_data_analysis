-- Q1
SELECT COUNT(*) AS delivered_orders_all_16w
        FROM orders_clean
        WHERE is_delivered;

-- Q2
SELECT city_clean,
               ROUND(SUM(gmv - refund_amt), 2) AS net_gmv,
               RANK() OVER (ORDER BY SUM(gmv - refund_amt) DESC) AS city_rank
        FROM orders_clean
        WHERE is_delivered AND since_launch
        GROUP BY 1
        ORDER BY city_rank;

-- Q3
SELECT ROUND(100.0 * AVG(CASE WHEN is_night THEN 1 ELSE 0 END), 2) AS night_order_share_pct
        FROM orders_clean
        WHERE is_delivered AND since_launch;

-- Q4
SELECT CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS window,
               ROUND(AVG(gmv), 2) AS aov_gmv
        FROM orders_clean
        WHERE is_delivered AND since_launch
        GROUP BY 1;

-- Q5
SELECT CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS window,
               ROUND(100.0 * AVG(CASE WHEN is_on_time THEN 1 ELSE 0 END), 2) AS on_time_pct
        FROM orders_clean
        WHERE is_delivered AND since_launch
        GROUP BY 1;

-- Q6
SELECT CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS window,
               ROUND(AVG(contribution_margin), 2) AS cm_per_order
        FROM delivered_since_launch_econ
        GROUP BY 1;

-- Q7
SELECT city_clean,
               ROUND(AVG(contribution_margin), 2) AS night_cm_per_order
        FROM delivered_since_launch_econ
        WHERE is_night
        GROUP BY 1
        ORDER BY night_cm_per_order ASC
        LIMIT 1;

-- Q8
WITH cust AS (
            SELECT customer_id, COUNT(*) AS night_orders
            FROM orders_clean
            WHERE is_delivered AND since_launch AND is_night
            GROUP BY 1
        )
        SELECT ROUND(100.0 * AVG(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END), 2) AS night_repeat_rate_pct
        FROM cust;

-- Q9
SELECT CASE WHEN is_night THEN 'Night' ELSE 'Day' END AS window,
               ROUND(100.0 * SUM(refund_amt) / SUM(gmv), 2) AS refund_rate_pct
        FROM orders_clean
        WHERE is_delivered AND since_launch
        GROUP BY 1;

-- Q12
WITH user_orders AS (
            SELECT e.customer_id,
                   e.experiment_group,
                   COUNT(o.order_id) AS night_orders
            FROM experiment_assignment e
            LEFT JOIN orders_clean o
              ON e.customer_id = o.customer_id
             AND o.is_delivered AND o.since_launch AND o.is_night
            GROUP BY 1, 2
        ),
        grp AS (
            SELECT experiment_group,
                   COUNT(*) AS assigned_users,
                   AVG(night_orders) AS night_orders_per_user
            FROM user_orders
            GROUP BY 1
        )
        SELECT experiment_group,
               assigned_users,
               ROUND(night_orders_per_user, 4) AS night_orders_per_user,
               ROUND(100.0 * (
                   night_orders_per_user /
                   MAX(CASE WHEN experiment_group = 'control' THEN night_orders_per_user END) OVER () - 1
               ), 2) AS pct_lift_vs_control
        FROM grp;

