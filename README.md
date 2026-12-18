# IPTV Unified BR

Índice de links públicos de televisão e vídeo, sem hospedar ou retransmitir vídeo. Escopo: TV brasileira e filmes/séries com indicação de áudio ou legenda em português. Catálogo FAST brasileiro incluído, com publicidade original. Sem garantia de disponibilidade geográfica, publicidade ou continuidade do sinal.

## Seleção de filmes

A playlist e a fila pessoal exigem **IMDb 7,0 ou mais** para filmes sob demanda. O filtro não se aplica a canais de TV e séries. Títulos sem nota ou identificação segura aguardam [revisão](public/revisao-filmes.json) fora das listas de reprodução. O arquivo distingue notas abaixo do corte de casos ainda sem confirmação.

A geração lê os [dados do IMDb](https://developer.imdb.com/non-commercial-datasets/) e cruza os identificadores de [filmes-imdb.json](filmes-imdb.json) com a base de notas. O cache é renovado após 24 horas. Se a atualização falhar, a última base disponível é reutilizada. A seleção pessoal usa o catálogo atualizado quando o servidor recarrega. Arquivos e legendas já salvos no dispositivo são preservados.

## Listas

A [playlist principal](https://raw.githubusercontent.com/barretospti/iptv-unified-br/main/public/playlist.m3u) separa sete grupos. TV ao vivo, Esportes, Canais de filmes, Canais de séries e Infantil têm programação linear. Filmes e Séries permitem escolher o vídeo. A edição brasileira do catálogo FAST não comprova individualmente a faixa de áudio.

Veja o [progresso da última rodada](public/PROGRESSO.md) e o [plano de retomada](RETOMADA.md). A fila pessoal prioriza até 50 filmes e 50 séries distintas. Para abri-la, use o link **Seleção prioritária M3U** no player do servidor pessoal. Ela pode incluir títulos ainda sem sincronia conferida.

- playlist.m3u: catálogo unificado
- brasil.m3u / portugues.m3u: conteúdo prioritário
- futebol.m3u / lutas.m3u / esportes.m3u: esportes
- cinema.m3u: canais de filmes ao vivo
- filmes.m3u / series.m3u: VOD
- monitorados-respondendo.m3u: canais prioritários com resposta de manifesto HLS ou mídia na última checagem
- status.json / canais-monitorados.json: contagens, fontes, erros e verificações

Atualização programada de seis em seis horas e por acionamento manual em Actions. O horário não é garantido pelo GitHub. A lista publicada anterior permanece quando a geração falha. A checagem de resposta HTTP/manifesto não comprova reprodução integral no Brasil.

## Fontes e critérios

Fontes estão identificadas no código build.py. A lista busca transmissões oferecidas gratuitamente pelos titulares e projetos que declaram esse critério. Não inclui credenciais, DRM ou sinais pagos deliberadamente. Pluto TV Brasil foi reincorporada por solicitação do usuário; outras regiões da Pluto permanecem excluídas. Algumas transmissões gratuitas têm comerciais próprios. A identificação de áudio/legendas depende dos metadados fornecidos. Se um titular solicitar retirada, abra uma issue indicando o canal e o endereço.

Referências para os canais prioritários:
- [Futebol — Doubo](https://doubo.tv/en/football/)
- [Lutas — Doubo](https://doubo.tv/en/combat-sports/)
- [Cinema — Doubo](https://doubo.tv/en/movies/)
- [Samsung TV Plus Brasil — catálogo oficial](https://www.samsung.com/br/tvs/smart-tv/samsung-tv-plus/)
- [SFT Combat — oficial](https://www.sftcombat.com/)
- [Adrenalina Freezone — oficial](https://www.filmelier.com/br/autor/adrenalina-freezone)

O catálogo Samsung confirma opções gratuitas, mas não é uma URL M3U independente. Não usamos extração de vídeos protegidos, credenciais ou contorno de restrições. Eventos gratuitos disponíveis apenas em YouTube ou apps próprios não são automaticamente convertidos em streams M3U.

## Streaming oficial

[Netflix, Disney+, HBO Max, Prime Video e Paramount+ — conteúdos oficiais gratuitos](streaming-oficial.md). Os links que exigem o player oficial são separados do M3U.

## Otimização e fontes adicionais (13/12/2026)

- A seleção de canais agora ocorre depois dos testes de resposta: versões que responderam têm preferência sobre URLs alternativas indisponíveis. A verificação de TV brasileira usa lotes de até 420 URLs por execução, com cache de 24 horas; VOD, até 100 por execução, com cache de 14 dias.
- Links com pelo menos três falhas ao longo de dois dias são temporariamente omitidos e continuam elegíveis para novos testes. Erros indicativos de restrições geográficas não provocam essa exclusão.
- A API VOD do IPTV Nexus é consultada diariamente, limitada a arquivos diretos do Internet Archive com licença Creative Commons ou indicação de domínio público e com filtro de português antes da publicação. A disponibilidade da API depende da fonte.
- Sete obras ou coletâneas brasileiras foram cadastradas com atribuição e referência de licença no Wikimedia Commons. Os créditos são preservados nas entradas M3U.
- EPG alternativo brasileiro: https://raw.githubusercontent.com/iptv-com/epg/main/guides/brazil.xml (a correspondência depende dos IDs dos canais).
- Libreflix, Tela Brasil, Spcine Play, Mercado Play, Samsung TV Plus, Runtime, NetMovies e Plex são fontes potenciais de conteúdo gratuito, mas a existência de um catálogo gratuito não equivale à existência de uma playlist M3U compatível. Não são importados catálogos protegidos nem páginas HTML como se fossem mídia direta.
- O arquivo status.json informa os resultados por categoria e o número de entradas efetivamente testadas. Testes HTTP e FFprobe não garantem reprodução integral nem disponibilidade regional.

## Ampliação do catálogo BR

A fonte Runtime BR é importada por uma lista explícita de IDs de canais brasileiros (até 12 candidatos por atualização). Os sinais em inglês e espanhol não entram. Runtime Ação, Crime, Romance, Comédia, CinEspanto e Família ficam no grupo Filmes; Tratamento de Choque e Runtime Series no grupo Séries; Toon Goggles em português no Infantil. A reprodução é verificada pelo mesmo processo das demais fontes.

Foram acrescentados Fantasma por Acaso (1946), Os Bandeirantes (1940) e a coletânea Brasilianas (1945–1964), com referência de autoria e licença na origem. A coletânea é uma única entrada, não uma lista de episódios.

## Execução local
```sh
python -m unittest discover
python -m pip install Pillow==12.2.0
python build.py
```

## Filmes internacionais e legendas externas

O catálogo aceita obras internacionais com áudio em português ou legenda em português, sem incluir canais internacionais. A busca automática verifica até 80 vídeos licenciados por execução, com cache de sete dias. Nas obras do Internet Archive, a legenda precisa corresponder ao nome completo do arquivo de vídeo, incluindo episódio e edição. Em obras selecionadas do Wikimedia Commons, o TimedText é associado ao arquivo específico. As legendas externas precisam ter identificação PT-BR e marcações de tempo válidas. Nas edições de `commons-ptbr.json`, o filtro verifica a quantidade de marcações e se a última alcança pelo menos 65% da duração sem ultrapassar o vídeo em mais de dez segundos. Para obras mudas marcadas com `intertitles`, exigimos letreiros nos quatro quartos do filme e cobertura até pelo menos 90% da duração. O intervalo médio permitido é maior porque há sequências inteiras sem texto. Uma faixa incompleta pode passar no filtro. A sincronia completa ainda precisa de revisão no player. As [traduções abertas](public/legendas-livres/README.md) mantêm a marcação de tempo da edição de origem. As legendas pessoais do OpenSubtitles ficam no dispositivo.

- [Playlist principal](https://raw.githubusercontent.com/barretospti/iptv-unified-br/main/public/playlist.m3u)
- [VOD com legenda externa](https://raw.githubusercontent.com/barretospti/iptv-unified-br/main/public/vod-legendado-externo.m3u)
- [Índice JSON de legendas e créditos](https://raw.githubusercontent.com/barretospti/iptv-unified-br/main/public/legendas.json)

O vínculo usa `#EXTVLCOPT:sub-file=` e um aviso no título. Alguns players ignoram a diretiva, inclusive versões de aplicativos chamadas OpenIPTV; nesse caso, utilize o arquivo original de legenda (URL no índice) em um player que aceite legendas externas. A busca integrada ao OpenSubtitles roda no GitHub Actions quando a chave da API está configurada. Nenhuma senha ou chave deve ser publicada neste repositório.


## OpenSubtitles — somente PT-BR

Crie um consumidor gratuito em https://www.opensubtitles.com/en/consumers com nome IPTVUnifiedBR. Em Settings → Secrets and variables → Actions, crie um repository secret chamado OPENSUBTITLES_API_KEY. Nunca coloque a chave em arquivos, commits, issues ou listas M3U.

A pesquisa automática usa a API REST oficial /subtitles, idioma pt-br, até 80 consultas por execução, com cache de 30 dias. Filmes precisam de título e ano correspondentes; séries precisam de título, temporada e episódio. Não usa traduções automáticas nem resultados marcados como apenas falas estrangeiras. Resultados são publicados em public/opensubtitles-ptbr.json como candidatos, sem chaves nem links temporários de download. A correspondência por título não comprova sincronização. Faça o download pessoal no OpenSubtitles ou no player com sua própria conta e respeite a cota. Não são publicados arquivos de legendas do OpenSubtitles no repositório público. A playlist principal somente inclui VOD com indicação de áudio em português ou legenda explicitamente PT-BR já disponível; encontrar um candidato na API não é suficiente para incluí-lo automaticamente. Legendas genéricas pt/por e PT-PT deixam de ser aceitas como evidência de legenda brasileira.


## Meta diária de expansão

- Objetivo: 50 filmes novos e 50 séries distintas novas por dia, com legenda PT-BR e mídia disponível. A meta é aspiracional e depende de títulos licenciados e legendas utilizáveis.
- A pesquisa distribui até 80 consultas por execução entre filmes e séries na proporção de 4 para 1, aproveitando as vagas ociosas da outra categoria. A meta de séries considera títulos de `series-alvo.json` com episódio numerado e agrupa os nomes alternativos de uma mesma série. A automação roda quatro vezes ao dia.
- O relatório `public/meta-diaria.json` separa inclusões efetivas das sugestões da API e não conta canais lineares, duplicatas ou episódios adicionais da mesma série. O primeiro relatório estabelece a base histórica.
- `public/opensubtitles-ptbr.json` lista candidatos para validação e download pessoal, sem republicação de legendas protegidas ou de URLs temporárias.

## Separação entre canais e catálogo sob demanda

A playlist principal mantém o endereço original e passa a utilizar sete grupos: TV ao vivo, Esportes, Canais de filmes, Canais de séries, Infantil, Filmes e Séries. Os dois últimos são exclusivamente VOD. As listas `public/filmes.m3u` e `public/series.m3u` contêm apenas títulos sob demanda; as listas `public/canais-filmes.m3u` e `public/canais-series.m3u` contêm apenas canais lineares. Os aliases `filmes-vod.m3u` e `series-vod.m3u` continuam disponíveis. Candidatos do OpenSubtitles não são tratados como títulos disponíveis antes da validação.

## Download automático pessoal das legendas (PT-BR)

O módulo `legendas_pessoais.py` usa o índice atualizado de candidatos e a API oficial para baixar os SRT no dispositivo do usuário. Antes de baixar, verifica a licença indicada no item do Internet Archive e o arquivo de mídia. A chave é lida da variável de ambiente `OPENSUBTITLES_API_KEY` ou solicitada de forma oculta no terminal. O segredo já cadastrado no GitHub não pode ser extraído pelo programa local: é necessário informar a mesma chave no primeiro uso. Opcionalmente, forneça um token de usuário via variável `OPENSUBTITLES_TOKEN`.

Em um computador com Python 3, baixe o script e execute:

```sh
python legendas_pessoais.py --watch --daily-limit 100
```

No Android, pode ser executado em um ambiente Python como Termux (use `python` após instalar Python). A opção --watch atualiza a cada seis horas enquanto o processo estiver aberto. Para uma execução única, retire --watch. O programa guarda o estado e os arquivos em `~/.iptv-br-pessoal/`, cria `playlist-pessoal.m3u` com os grupos Filmes/Séries separados dos canais e respeita o menor limite entre a cota da API e o limite local. Não reinicia a cota da API nem contorna erros de autorização. FFprobe, quando disponível, verifica se o último timestamp não excede a duração do vídeo; sem hash correspondente, a sincronia continua pendente de conferência. VLC é a referência para a diretiva de legenda local; OpenIPTV pode ignorá-la. O programa não altera a playlist pública. Não publique a pasta pessoal, credenciais ou legendas baixadas.

O teste de integração no Actions solicita no máximo uma legenda e valida seu formato em memória; não publica o arquivo. A pesquisa pública continua automática, mas o download pessoal recorrente exige o programa aberto no dispositivo.

## Legendas sob demanda, sem download manual

O servidor pessoal `legendas_servidor.py` gera uma M3U que referencia legendas locais sob demanda. Baixe `legendas_servidor.py` e `legendas_pessoais.py` para a mesma pasta, execute `python legendas_servidor.py`, informe sua chave OpenSubtitles de forma oculta e copie o endereço **Playlist pessoal** exibido. Adicione-o uma única vez a um player que respeite `#EXTVLCOPT:sub-file=`. O catálogo público é atualizado automaticamente a cada 15 minutos de uso; a legenda é baixada quando o player a solicita, verificada e reutilizada no dispositivo. O endereço **Player no navegador** é uma alternativa que carrega WebVTT automaticamente para os vídeos suportados pelo navegador. O servidor precisa ficar aberto no mesmo dispositivo, vinculado exclusivamente a 127.0.0.1. Não compartilhe o endereço de acesso, não exponha a porta à Internet e não publique a pasta de legendas. A chave do GitHub não é exportada para o dispositivo. A cota efetiva do OpenSubtitles continua valendo. O OpenIPTV ainda não foi testado; um player que ignore a diretiva M3U não solicitará a legenda. O arquivo de vídeo e a legenda devem ter uso autorizado; a correspondência de título e a verificação de duração não garantem sincronização integral.
