# FALHAS — apps-musica-animacao

| data | o que quebrou | menor correção | prompt \| infra |
|---|---|---|---|
| 2026-11-29 | gerar_musica.py montava a faixa inteira na memória (~320 MB/min; 1 h ≈ 19 GB) — achado pelo revisor | gravar em blocos de 10 s com chuva periódica de 20 s; 1 h = ~100 MB | infra |
| 2026-11-29 | Agnes recusou o pedido (HTTP 400: keyframe não aceita aspect_ratio) | não mandar aspect_ratio no keyframe (videos-agnes) | infra |
