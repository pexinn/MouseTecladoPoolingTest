**Idioma / Language:** [🇧🇷 Português](README.md) | [🇺🇸 English](README.en.md)

# Polling Rate Benchmark (Windows)

Ferramenta leve e **100% em Python puro (zero dependências externas)** para medir o impacto real do **polling rate** do mouse e do teclado (`1000 Hz`, `2000 Hz`, `4000 Hz`, `8000 Hz`) no desempenho do Windows 10/11 — com **interface bilíngue (`PT-BR` / `English`)** e **recomendação automática** ao final dos testes.

---

## Por que testar? (O stutter que ninguém desconfia)

Usar **polling rate mais alto** (`2000 Hz`, `4000 Hz`, `8000 Hz`) dobra ou multiplica a quantidade de interrupções USB/HID que o Windows precisa processar por segundo. Em muitos PCs — principalmente com abas WebHID ou softwares de periféricos abertos em segundo plano — isso pode causar **micro-stutters, picos de frame time e quedas de 1% Low** que você frequentemente culpa na placa de vídeo, nos drivers ou no jogo, **sem nem desconfiar que a causa é o mouse ou o teclado**.

Esta ferramenta ajuda a tirar a dúvida em menos de 1 minuto comparando os seus próprios periféricos lado a lado (e ainda permite isolar **mouse vs. teclado**).

---

## Como baixar e usar (passo a passo)

### Opção 1 — Sem Git (mais fácil)

1. **Instale o Python 3.10+ (apenas uma vez):**
   - Baixe em https://www.python.org/downloads/
   - Na primeira tela do instalador, **marque a opção `"Add python.exe to PATH"`** (muito importante!).
   - Conclua a instalação normalmente.
2. **Baixe este projeto no GitHub:**
   - Clique no botão verde **`<> Code`** no topo desta página.
   - Clique em **`Download ZIP`**.
3. **Extraia a pasta:**
   - Clique com o botão direito no arquivo `.zip` baixado → **`Extrair Tudo...`** → **`Extrair`**.
4. **Execute o programa:**
   - Abra a pasta extraída e dê **duplo clique em `run.bat`**.
   - Pronto! Não precisa instalar nenhuma biblioteca (`pip install`).

### Opção 2 — Com Git (terminal)

```powershell
git clone https://github.com/pexinn/MouseTecladoPoolingTest.git
cd MouseTecladoPoolingTest
python polling_bench.py
```

---

## Como fazer o teste dentro do programa

1. **Idioma:** o programa abre em **PT-BR** por padrão. Você pode alternar para **EN (English)** no canto superior direito a qualquer momento.
2. **Feche softwares / abas WebHID** do mouse e do teclado (ex.: Chrome aberto no configurador) antes de começar — eles aumentam bastante o overhead USB/HID.
3. **Primeiro perfil:** configure mouse e teclado em **`1000 Hz`** e clique em **`1. 1000 Hz (Ref)`**.
4. **Siga o banner colorido + contagem + bipes sonoros:**
   - **Âmbar (`3..2..1`):** solte o mouse e o teclado.
   - **Vermelho (`PARADO`):** não toque em nada por 10s (baseline do perfil).
   - **Azul (`4..3..2..1`):** prepare a mão e mantenha a janela em foco.
   - **Verde (`ATIVO`):** mova o mouse em círculos contínuos e alterne `W/A/S/D` por 10s.
5. **Segundo perfil:** mude para **`2000 Hz`** (ou `4000 / 8000 Hz`), feche o software do periférico e clique no botão correspondente.
   - *Dica:* para descobrir se o peso vem do **mouse** ou do **teclado**, teste também **`3. Mouse 2k + Tecl 1k`** e **`4. Mouse 1k + Tecl 2k`**.
6. Leia a **Recomendação Automática** e os percentuais na tabela. Use **`Copiar Relatório`** para compartilhar seus resultados!

---

## O que ela mede?

- **Mouse Hz real (média / pico 1s)** via *Win32 Raw Input* em primeiro plano (sem o *coalescing* de 125 Hz do Windows 11).
- **Uso de CPU total (%)**, **Interrupções/s** e **DPC Time (%)** via Windows PDH (`PdhAddEnglishCounterW`, funciona em Windows em qualquer idioma).
- **Throughput multicore (`ticks/s`)** e **estabilidade 1% pior (`p99 ms`)** sob carga máxima (`BELOW_NORMAL_PRIORITY_CLASS`).

---

## Como interpretar a recomendação

- **Baixo impacto (`> -2,5%` throughput e `< +12%` p99):** pode usar o polling alto tranquilamente.
- **Impacto moderado (`-2,5%` a `-5%` throughput ou `+12%` a `+25%` p99):** viável para competitivo; para eficiência/bateria, `1000 Hz` (ou `Teclado 2000 Hz + Mouse 1000 Hz`) costuma ser melhor.
- **Alto impacto (`<= -5%` throughput ou `>= +25%` p99):** recomenda-se manter `1000 Hz` (especialmente no mouse).

> **Nota técnica:** como o próprio listener Python processa cada mensagem `WM_INPUT` na thread principal, a perda real de FPS em jogos nativos em C++ costuma ser **ainda menor** que a exibida neste teste sintético. O benchmark é ideal para comparar o seu próprio PC em diferentes taxas de polling (A/B).

---

## Dúvidas rápidas (FAQ)

- **Apareceu aviso azul do Windows (SmartScreen) ao abrir o `run.bat`?** Clique em *Mais informações* → *Executar assim mesmo* (isso ocorre em qualquer `.bat` baixado da internet; o código é aberto e pode ser inspecionado antes de rodar).
- **Precisa instalar pacotes com `pip`?** Não! Usa apenas a biblioteca padrão do Python (incluindo Tkinter).
- **Onde ficam salvos os meus resultados?** Em `polling_results.json`, criado localmente na mesma pasta (ignorado pelo `.gitignore`).
- **Posso usar os testes sem interface gráfica?** Para validar rapidamente o ambiente: `python polling_bench.py --selftest`.

---

## Licença

MIT — veja [LICENSE](LICENSE).

---

## ☕ Me pague um café

Se essa ferramenta te ajudou a descobrir um stutter escondido ou ajustar seu setup, considere apoiar com um café via Pix:

![Me pague um café via Pix](assets/pix-qr.png)

- **Chave Pix (aleatória):** `3182d0f3-1261-48ad-ad30-cddce89f49f7`
- **Pix Copia e Cola:**

```text
00020126580014br.gov.bcb.pix01363182d0f3-1261-48ad-ad30-cddce89f49f75204000053039865802BR5922Polling Rate Benchmark6006BRASIL62070503***63044CB4
```
