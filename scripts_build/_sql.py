Q = {}
Q[1] = """
SELECT ano, ranking, hotel, tier, ROUND(receita_total/1e6, 2) AS receita_total_milhoes_usd
FROM (
  SELECT d.year AS ano, h.name AS hotel, h.tier AS tier,
         SUM(d.room_revenue + d.ancillary_revenue) AS receita_total,
         RANK() OVER (PARTITION BY d.year ORDER BY SUM(d.room_revenue + d.ancillary_revenue) DESC) AS ranking
  FROM daily_market d JOIN hotels h ON h.hotel_id = d.hotel_id
  GROUP BY d.year, h.hotel_id
)
ORDER BY ano, ranking;"""
Q[2] = """
SELECT h.tier,
       d.season AS estacao,
       ROUND(100.0 * SUM(d.rooms_sold) / SUM(d.rooms_available), 1) AS ocupacao_pct,
       ROUND(AVG(d.adr), 1)                                         AS adr_medio_usd,
       ROUND(SUM(d.room_revenue) / SUM(d.rooms_sold), 1)            AS adr_ponderado_usd
FROM daily_market d JOIN hotels h ON h.hotel_id = d.hotel_id
GROUP BY h.tier, d.season
ORDER BY CASE h.tier WHEN 'luxury' THEN 1 WHEN 'upscale' THEN 2 WHEN 'boutique' THEN 3 WHEN 'midscale' THEN 4 ELSE 5 END,
         CASE d.season WHEN 'winter' THEN 1 WHEN 'spring' THEN 2 WHEN 'summer' THEN 3 ELSE 4 END;"""
Q[3] = """
SELECT h.hotel_id, h.name AS hotel, h.tier,
       COUNT(*)                                             AS avaliacoes,
       SUM(CASE WHEN r.rating <= 2 THEN 1 ELSE 0 END)       AS notas_1_ou_2,
       ROUND(100.0 * SUM(CASE WHEN r.rating <= 2 THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_1_ou_2
FROM reviews r JOIN hotels h ON h.hotel_id = r.hotel_id
GROUP BY h.hotel_id
HAVING 1.0 * SUM(CASE WHEN r.rating <= 2 THEN 1 ELSE 0 END) / COUNT(*) > 0.30
ORDER BY pct_1_ou_2 DESC;"""
Q[4] = """
SELECT s.scenario_id AS cenario, s.label AS descricao,
       COUNT(r.review_id)      AS avaliacoes,
       ROUND(AVG(r.rating), 2) AS nota_media,
       s.recovery_action       AS acao_de_recuperacao_recomendada
FROM review_scenarios s LEFT JOIN reviews r ON r.scenario_id = s.scenario_id
GROUP BY s.scenario_id
ORDER BY nota_media DESC;"""
Q[5] = """
SELECT action AS decisao,
       COUNT(*) AS decisoes,
       SUM(outcome = 'better')   AS melhor,
       SUM(outcome = 'in line')  AS em_linha,
       SUM(outcome = 'worse')    AS pior,
       ROUND(100.0 * SUM(outcome = 'better') / COUNT(*), 1) AS pct_melhor,
       ROUND(100.0 * SUM(outcome = 'worse')  / COUNT(*), 1) AS pct_pior
FROM rate_decisions
GROUP BY action
ORDER BY CASE action WHEN 'raise' THEN 1 WHEN 'hold' THEN 2 ELSE 3 END;"""
Q[6] = """
SELECT rating AS nota,
       COUNT(*) AS avaliacoes,
       SUM(CASE WHEN response_text <> '' THEN 1 ELSE 0 END) AS respondidas,
       ROUND(100.0 * SUM(CASE WHEN response_text <> '' THEN 1 ELSE 0 END) / COUNT(*), 1) AS pct_respondidas,
       ROUND(AVG(response_hours), 1) AS horas_medias_ate_resposta
FROM reviews
GROUP BY rating
ORDER BY rating;"""
Q[7] = """
SELECT h.hotel_id, h.name AS hotel, h.tier,
       COUNT(*)                                       AS semanas,
       ROUND(AVG(w.rgi), 1)                           AS rgi_medio,
       ROUND(100.0 * SUM(w.rgi < 100) / COUNT(*), 0)  AS pct_semanas_abaixo_do_comp_set,
       ROUND(AVG(w.mean_rating), 2)                   AS nota_media_semanal
FROM weekly_performance w JOIN hotels h ON h.hotel_id = w.hotel_id
GROUP BY h.hotel_id
HAVING AVG(w.rgi) < 100
   AND AVG(w.mean_rating) > (SELECT AVG(rating) FROM reviews)
ORDER BY rgi_medio;"""
