# Kling × Agnes — o mesmo loop, medido (29/11/2026)

Mesma imagem (Codex `image_gen`, `cenas/foco.png` e `cenas/relaxar.png`), mesmo prompt de movimento
(`prompts/<cena>.txt`), pedido de loop de 5 s que começa e termina na imagem. Script: `comparar.sh`.

| | Kling (kling-video-v3_0) | Agnes (agnes-video-2.5-flash) |
|---|---|---|
| Acesso | assinatura Kling do Nei (CLI `kling`, plano Pro) | API Agnes (skill videos-agnes) |
| Custo | **40 créditos por vídeo** (2.659,8 → 2.579,8 nos dois) | **US$ 0** |
| Tempo para gerar | 193 s (foco) · 180 s (relaxar) | 190 s (foco) · 207 s (relaxar) |
| Resolução | 1920×1080, 24 fps | 1260×720, 24 fps |
| Emenda do loop (SSIM 1º × último quadro; 1 = idêntico) | **0,986** · **0,981** | 0,695 · 0,841 |
| Quanto se mexe (SSIM 1º × quadro 60; menor = mais movimento) | 0,986 · 0,982 (quase parado) | **0,743** · **0,812** (mais vivo) |
| Marca d'água | a resposta traz o link com marca ("KlingAI 3.0") **e** o `urlWithoutWatermark`; o kit baixa o sem marca | não |
| Falhas | nenhuma | 1ª tentativa recusada: a API passou a recusar `aspect_ratio` no modo de quadros-chave; corrigido no `videos-agnes/imagem_video.py` |

## Leitura

- **Kling** fecha o loop quase perfeito e em 1080p, mas mexe pouco (chuva e vapor discretos). A primeira versão baixada tinha marca d'água porque o
  script pegava o primeiro link; a resposta também traz o arquivo sem marca, que é o usado no player (emenda 0,987 e 0,982).
  Bom para fundo calmo que repete o dia inteiro.
- **Agnes** é grátis, sem marca e mais vivo (chuva escorrendo, vagalumes), mas a emenda aparece: o último quadro não
  volta exatamente à imagem. Na nossa leitura visual, abaixo de ~0,9 dá para ver o pulo. Para usar em loop, cruze o fim com o começo (fade de 0,5 s) ou use como clipe de entrada. Medido: o fade de 0,5 s levou a emenda do Agnes (foco) de 0,70 para 0,90 (comando no PLAYBOOK, passo 4).
- Nenhum dos dois precisa de equipe: imagem + uma frase de movimento → loop em ~3 minutos.

## Arquivos

- `resultados/<cena>/kling/loop.mp4`, `resultados/<cena>/agnes/loop.mp4` — os originais.
- `resultados/<cena>/tempos.log` — início e fim de cada geração (segundos desde 1970).
- `../player/midia/` — as versões leves usadas no player de demonstração.
