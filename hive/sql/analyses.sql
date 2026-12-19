USE ecommerce;

-- 1. Chiffre d'affaires par catégorie (top 10)
SELECT category, COUNT(*) AS nb_ventes, ROUND(SUM(total_value), 2) AS chiffre_affaires
FROM sales_items
GROUP BY category
ORDER BY chiffre_affaires DESC
LIMIT 10;

-- 2. Chiffre d'affaires par État du client (top 10)
SELECT customer_state, ROUND(SUM(total_value), 2) AS chiffre_affaires
FROM sales_items
GROUP BY customer_state
ORDER BY chiffre_affaires DESC
LIMIT 10;

-- 3. Évolution mensuelle
SELECT year, month, COUNT(*) AS nb_ventes, ROUND(SUM(total_value), 2) AS chiffre_affaires
FROM sales_items
GROUP BY year, month
ORDER BY year, month;

-- 4. Répartition des événements par statut de commande
SELECT order_status, COUNT(*) AS nb_commandes
FROM order_events
GROUP BY order_status
ORDER BY nb_commandes DESC;

-- 5. Modes de paiement et nombre moyen de mensualités
SELECT payment_type, COUNT(*) AS nb, ROUND(AVG(payment_installments), 2) AS mensualites_moy
FROM order_events
GROUP BY payment_type
ORDER BY nb DESC;