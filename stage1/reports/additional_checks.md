# Additional raw-data diagnostics

These are checks on temporary views. The original files remain unchanged.

## Status by test flag

```text
is_test     False  True 
status                  
CANCELLED    8762     31
DELIVERED  320442    886
REFUNDED    10128      0
```

## Status and missing delivery duration

```text
             size   count
status                   
CANCELLED    8793       0
DELIVERED  321328  321328
REFUNDED    10128       0
```

## GMV by status

```text
            count      min        mean      max
status                                         
CANCELLED    8793     1.00  557.705213  3243.64
DELIVERED  321328     1.00  565.154411  4088.40
REFUNDED    10128 -3166.67 -337.163225   -24.55
```

## Test customer IDs

```text
customer_id
C_TEST_QA    917
Name: count, dtype: int64
```

## Repeated order IDs after removing exact copies for diagnosis

```text
{'rows': 5138, 'distinct_ids': 2569, 'status_counts': {'DELIVERED': 4848, 'REFUNDED': 162, 'CANCELLED': 128}}
```

## Examples of non-identical rows sharing an order ID

```text
order_id customer_id store_id rider_id      city           created_at source_system    status    gmv  discount  delivery_fee promo_code  promised_minutes  delivered_minutes  is_test
O0043043     C014653   SGUR04  RGUR013  Gurugram  2026-08-21 16:59:37           app DELIVERED 406.46       0.0          15.0        NaN                10                8.0    False
O0120949     C024853   SBEN06  RBEN045 Bengaluru 2026-09-17T03:54:06Z    legacy_pos DELIVERED 450.92       0.0          15.0        NaN                10                8.0    False
O0284371     C006606   SBEN00  RBEN005 Bangalore  2026-11-15 21:15:47           app DELIVERED 639.95      75.0          15.0     SAVE15                10               10.0    False
O0325616     C041698   SMUM02  RMUM020    Mumbai  2026-11-22 00:48:45           app DELIVERED 565.83       0.0          25.0        NaN                15               17.0    False
O0232023     C039201   SMUM05  RMUM031    Mumbai  2026-10-24 09:05:40           app DELIVERED 459.09       0.0          15.0        NaN                10                9.0    False
O0120907     C024769   SMUM06  RMUM039    Mumbai  2026-09-18 16:25:03           app DELIVERED 618.73       0.0          15.0        NaN                10               11.0    False
O0319942     C037298   SBEN02  RBEN048 Bangalore  2026-11-16 14:46:40           app DELIVERED 631.07      75.0          15.0     SAVE15                10                8.0    False
O0078739     C011976   SBEN03  RBEN003 Bengaluru  2026-09-04 12:30:07           app DELIVERED 203.02       0.0          15.0        NaN                10                8.0    False
```

## Columns varying within repeated IDs after exact-copy removal

```text
city                 1794
created_at           1547
source_system        1547
customer_id             0
store_id                0
rider_id                0
status                  0
gmv                     0
discount                0
delivery_fee            0
promo_code              0
promised_minutes        0
delivered_minutes       0
is_test                 0
dtype: int64
```

## Repeated IDs after diagnostic time and city alignment

```text
{'ids_with_different_IST_times': 0, 'ids_with_different_standard_cities': 0}
```

## IST time range and launch boundary (raw rows)

```text
{'min': '2026-08-03 06:00:31+05:30', 'max': '2026-11-23 05:03:47+05:30', 'parse_failures': 0, 'since_launch': 186895, 'night_since_launch': 32527}
```

## Delivered night rows since launch at non-enabled stores (raw, includes tests and duplicates)

```text
0
```

## Store flags by city

```text
night_enabled  False  True 
city                       
Bengaluru          3      4
Gurugram           3      4
Hyderabad          3      4
Mumbai             3      4
```

## Experiment assignments by group

```text
experiment_group
free_delivery    21098
control          20902
Name: count, dtype: int64
```

## Assignments without any raw order

```text
1598
```

## Raw orders without assignment

```text
is_test  status   
True     DELIVERED    886
         CANCELLED     31
Name: count, dtype: int64
```

## Raw rider and store cities disagree

```text
0
```

## Refund linkage checks

```text
{'refund_rows': 10128, 'missing_original': 0, 'original_statuses': {'DELIVERED': 10128}, 'customer_mismatch': 0, 'store_mismatch': 0}
```