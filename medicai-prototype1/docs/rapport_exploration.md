# Rapport d'exploration

Dimensions : 90000 lignes x 19 colonnes

## Colonnes et types

user_id                object
date                   object
age                     int64
gender                 object
height_cm             float64
weight_kg             float64
steps                   int64
distance_km           float64
workout_type           object
workout_minutes         int64
calories_burned       float64
active_minutes          int64
resting_heart_rate    float64
avg_heart_rate        float64
sleep_hours           float64
sleep_quality           int64
water_liters          float64
stress_level            int64
mood                   object

## Valeurs manquantes

user_id                   0
date                      0
age                       0
gender                    0
height_cm                 0
weight_kg                 0
steps                     0
distance_km               0
workout_type          31346
workout_minutes           0
calories_burned           0
active_minutes            0
resting_heart_rate        0
avg_heart_rate            0
sleep_hours               0
sleep_quality             0
water_liters              0
stress_level              0
mood                      0

## Doublons de lignes : 0

## Couverture

Utilisateurs distincts : 500
Periode : du 2026-01-01 au 2026-06-29

Doublons (utilisateur, date) : 0

## Statistiques descriptives

            age  height_cm  weight_kg     steps  distance_km  workout_minutes  calories_burned  active_minutes  resting_heart_rate  avg_heart_rate  sleep_hours  sleep_quality  water_liters  stress_level
count  90000.00   90000.00   90000.00  90000.00     90000.00         90000.00         90000.00        90000.00            90000.00        90000.00      90000.0       90000.00       90000.0      90000.00
mean      43.51     168.72      74.64   7810.95         5.94            25.85          2324.81           96.36               72.10           93.77          7.0           3.49           2.2          5.53
std       15.22       9.44      14.49   3457.86         2.63            22.29           418.46           38.52                4.89            7.23          1.0           0.88           0.6          2.87
min       18.00     149.00      17.40    300.00         0.23             0.00          1110.00            2.00               53.00           70.00          3.5           1.00           0.5          1.00
25%       30.00     162.00      64.70   5304.00         4.03             0.00          2017.00           69.00               69.00           88.00          6.3           3.00           1.8          3.00
50%       42.50     168.00      73.70   7779.00         5.91            29.00          2291.00           96.00               72.00           94.00          7.0           4.00           2.2          6.00
75%       58.00     176.00      84.10  10265.00         7.80            44.00          2594.00          123.00               75.00           99.00          7.7           4.00           2.6          8.00
max       69.00     198.00     116.20  22033.00        16.75           120.00          4538.00          236.00               94.00          125.00         10.0           5.00           4.9         10.00

## Apres preparation

88500 lignes conservees sur 90000 (1500 retirees : valeurs manquantes ou premiers jours sans historique).

Repartition de la variable cible :

count    88500.00
mean        72.10
std          4.89
min         53.00
25%         69.00
50%         72.00
75%         75.00
max         94.00

Correlations avec la cible :

sleep            -0.141
steps            -0.371
stress           -0.002
prev_target       0.281
rolling_target    0.451
target            1.000