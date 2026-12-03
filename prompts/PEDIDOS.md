# Pedidos prontos — apps-musica-animacao

Cole no Claude Code ou no Codex, numa pasta sua. Nenhum pedido gasta crédito nem publica nada antes do seu sim.

## 1. Montar o clima do meu app (o pedido do guia)

```text
Leia o repositório https://github.com/linnoff88-dev/arckhe-apps-musica-animacao (README, PLAYBOOK.md, musica/, comparacao/ e
player/). Quero música e animação para o meu app, nestes climas: [EX.: foco, relaxar]. (1) Gere a trilha de cada clima
com musica/gerar_musica.py (uma prévia de 1 minuto primeiro; a faixa longa só depois do meu ok). (2) Para cada clima,
gere a imagem de fundo (se você não gera imagem, me diga e eu trago uma minha) e escreva a frase de movimento em
inglês, no formato de comparacao/prompts/. (3) Me mostre o custo
de animar com o Kling (créditos da minha assinatura) e com o Agnes, e espere eu escolher. (4) Monte tudo num player como
o player/index.html. Não gaste créditos nem publique nada sem o meu sim.
```

## 2. Faixa longa para o dia todo

```text
Gere com musica/gerar_musica.py a faixa de [clima] com [60] minutos, com chuva, e grave .mp3 também. Antes, me diga o
tamanho do arquivo. Confira que ela começa e termina sem corte (o teste test_loop_sem_corte cobre isso).
```

## 3. Um clima novo

```text
Crie um clima novo chamado [nome] no gerar_musica.py: me proponha a batida (em Hz), a nota de base e os acordes, com uma
frase explicando por que combinam com [atividade]. Acrescente o clima nos testes e rode os testes.
```

## 4. Animar com o Kling (minha assinatura)

```text
Anime comparacao/cenas/[cena].png com o Kling pela CLI kling (modelo kling-video-v3_0, 5 s, primeiro e último quadro
iguais, sem áudio), com o prompt de comparacao/prompts/[cena].txt. Antes, rode kling account e me diga os créditos
que vai gastar. Depois, meça a emenda do loop como em comparacao/RESULTADO.md.
```

## 5. Animar com o Agnes

```text
Anime comparacao/cenas/[cena].png com o Agnes (videos-agnes/imagem_video.py --segundos 5 --loop) com o prompt de
comparacao/prompts/[cena].txt. Depois, se a emenda aparecer, cruze o fim com o começo (fade de 0,5 s) com o ffmpeg.
```

## 6. Pôr no app

```text
Coloque o player deste kit dentro do meu app [caminho], com os climas que escolhi. Se o app for do Claude, siga o kit
apps-free (https://github.com/linnoff88-dev/apps-free) para ele funcionar sem internet, no celular e no computador.
```
