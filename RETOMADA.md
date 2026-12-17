# IPTV BR — ordem de trabalho

Leia primeiro [o progresso automático](public/PROGRESSO.md). Cada publicação do GitHub Actions atualiza esse arquivo e o histórico em [meta-diaria.json](public/meta-diaria.json). O Git preserva as rodadas anteriores.

## Prioridade atual

A cada três horas, dedicar 70% da curadoria a filmes, 20% a séries e 10% a mininovelas e minisséries. O corte obrigatório para filmes sob demanda é IMDb **7,0 ou mais**, inclusive na fila pessoal. Priorizar suspense, ação, crime, ficção científica e clássicos. Não aplicar o corte a séries ou canais lineares.

Em cada revisão, conferir [as pendências](public/revisao-filmes.json). Para filmes sem identificação, confirmar o título original, o ano e a edição antes de registrar o identificador em [filmes-imdb.json](filmes-imdb.json). Evitar homônimos. Se um título já mapeado não tiver votos suficientes para uma nota, aguardar a próxima atualização da base. Conferir o resultado da geração e registrar as mudanças.

Na busca de legendas, cada lote de 80 consultas comporta 56 filmes, 16 episódios de séries e 8 de mininovelas ou minisséries quando há candidatos suficientes. Redistribuir as vagas ociosas. A classificação usa as minisséries marcadas em series-alvo.json e os títulos de minisséries-alvo.json. Consultar os três grupos em cada rodada. Contabilizar a obra episódica uma única vez na meta de séries. Manter a busca em lote de todas as séries de `series-alvo.json` e a meta diária de 50 filmes.

## 17/12/2026

### Revisão de 17h12 de Brasília

- De `143ec6d` a `c35a841`, mais dois filmes (71 para 73), nenhuma série nova e nenhuma mininovela ou minissérie nova. Mantidos 32 episódios. Os dois Steamboat mudaram de ordem. O contador diário de mídia confirmada foi de 9 para 11/50 filmes e continua em 0/50 séries. As duas estreias ainda não constam da lista verificada.
- Filmes (70%). Three Ages (1923, tt0014538, 7,0) e o suspense The Unknown (1927, tt0018528, 7,7), de Tod Browning. Conferidos em 17/12 nas bases [IMDb de títulos](https://datasets.imdbws.com/title.basics.tsv.gz) e [notas](https://datasets.imdbws.com/title.ratings.tsv.gz). Dois IDs novos. A revisão inicial tinha 141 candidatos e nove filmes do catálogo abaixo de 7, além de 18 sem nota confirmada. Nenhum deles liberado. Lista e duas filas pessoais passaram pelo corte.
- As duas cópias em domínio público no Commons e as seis mídias pendentes da rodada anterior responderam HTTP 206 localmente. Decodificadas as duas versões de 240p sem áudio. Sem TimedText nas seis variantes pesquisadas, foram criadas 456 marcações PT-BR por IA a partir dos letreiros e ações, com [créditos e limitações](public/legendas-livres/README.md). The Unknown é a versão curta de 52min01s, com tela preta após os créditos. Sincronia aproximada, ainda sem teste no aparelho.
- Séries (20%). Atualização de 30 fontes e duas buscas em lote com buscar_series.py, antes e depois da ampliação. São 63 séries, com Will Trent por assinatura na Disney+ e Netflix. Mininovelas e minisséries (10%) somam 31 alvos, incluindo The Crowded Room na Apple TV e Sniper Americano: A Última Rodada com 63 episódios na ReelShort. Prévia gratuita na web sem confirmação de permissão para reprodução externa de todos os capítulos com legenda PT-BR. Nos 36 arquivos, apenas o canal Animal Kingdom, descartado. [Fontes e ofertas](SERIES.md).
- 43 testes e [Actions 50146713254](https://github.com/barretospti/iptv-unified-br/actions/runs/50146713254) passaram. As quatro listas públicas na main e na revisão gerada coincidiram com o checkout. São 491 itens gerais, 403 com resposta de mídia ou manifesto (antes 401/489), 59 legendas conferidas e 28.711 marcações. Zero consultas ao OpenSubtitles na geração.
- Próxima rodada. Priorizar [The Last Command](https://commons.wikimedia.org/wiki/File:The_Last_Command_(1928).webm) (1928, 7,9, tt0019071, HTTP 206) e [Orlacs Hände](https://commons.wikimedia.org/wiki/File:Orlacs_H%C3%A4nde_(1924).webm) (1924, 7,0, tt0015202). Ambos indicados como domínio público, sem TimedText nas seis variantes pesquisadas. Conferir edições, áudio e letreiros antes de traduzir. O Homem que Ri já está publicado. Acompanhar as oito verificações de mídia pendentes e repetir a busca das 94 obras episódicas após renovar fontes.

### Revisão de 14h13 de Brasília

- De `19b9eac` a `96eac90`, três filmes novos (68 para 71), nenhuma série ou mininovela/minissérie nova e 32 episódios mantidos. Sherlock Jr. só mudou de posição. O contador diário de mídia confirmada passou de 8 para 9/50 filmes e continua em 0/50 séries. Nenhuma das três estreias desta rodada apareceu em verificados.m3u.
- Filmes (70%). Publicados o longa criminal Underworld (1927, tt0018526, 7,5) e os curtas The High Sign (1921, tt0012278, 7,6) e The Play House (1921, tt0012570, 7,4). Conferência em 17/12 por ano e título nas bases [IMDb de obras](https://datasets.imdbws.com/title.basics.tsv.gz) e [notas](https://datasets.imdbws.com/title.ratings.tsv.gz). Três IDs cadastrados. Nenhum filme abaixo de 7 ou sem nota na reprodução ou nas duas filas. Sem correspondências novas seguras na revisão.
- Commons indicou domínio público. HTTP 206 local para os três originais e os quatro da rodada anterior. Versões de 240p da mesma edição decodificadas integralmente, sem áudio. Sem TimedText nas seis variantes consultadas. Foram criadas 533 marcações PT-BR por IA com letreiros adaptados e ações descritas, tempos aproximados e [créditos por edição](public/legendas-livres/README.md). Sincronia no aparelho pendente.
- Séries (20%). Atualizadas 30 fontes locais de canais, conteúdo misto e séries. Duas execuções de buscar_series.py, antes e depois da ampliação. Agora são 62 séries, incluindo The Chi sem oferta brasileira identificada e Presumed Innocent na Apple TV. Mininovelas e minisséries (10%) somam 29 alvos, incluindo Defending Jacob na Apple TV. Consultado também Novelah Drama no YouTube, sem confirmação de sequência completa PT-BR e licença para reprodução direta. Em 36 arquivos só coincidiu o canal Animal Kingdom, descartado. [Ofertas e fontes](SERIES.md).
- Passaram 43 testes e as Actions 50109391052 e 50110672056. Após renovação do cache, as quatro URLs da main e da revisão publicada coincidiram com os arquivos locais. São 489 itens gerais, 401 com resposta de mídia ou manifesto (antes 397/486), 57 legendas conferidas e 28.255 marcações. Zero consultas ao OpenSubtitles na geração final.
- Próxima rodada. Retestar as seis mídias ainda fora da lista verificada e conferir a sincronia. Seguir com Three Ages (1923, tt0014538, 7,0), cópia Commons de 63min59s em domínio público com HTTP 206 e sem faixa TimedText localizada. Preparar PT-BR e seguir buscando crime e ficção científica. Descartados por nota College (6,9), Day Dreams (6,9), The Paleface (6,8), The Blacksmith (6,8) e The Racket (6,5). Renovar a pesquisa das 91 obras episódicas e procurar distribuidores externos.

### Revisão de 11h13 de Brasília

- De `19587d0` a `db83a3b`, entraram quatro filmes únicos, de 64 para 68. Séries e mininovelas/minisséries sem acréscimos, com 32 episódios no total. Ornamental Hairpin e Outubro já estavam na lista. O contador diário de mídia confirmada marca 8/50 filmes e 0/50 séries e inclui retornos.
- Filmes (70%). Dois longas, The Penalty (1920, 7,3, crime) e Our Hospitality (1923, 7,7), e dois curtas, The Boat (1921, 7,1) e The Electric House (1922, 7,2). Notas conferidas em 17/12 na [base IMDb](https://datasets.imdbws.com/title.ratings.tsv.gz). Três novos IDs e um existente. Nenhum filme abaixo de 7 ou sem nota na lista e nas duas filas. Revisão sem novas correspondências seguras. The Bat (1926), Outside the Law (1920) e Aelita (1924) abaixo do corte. Scarlet Street aguarda legenda com licença e edição compatíveis.
- Originais do Commons em domínio público com resposta parcial HTTP 206 local. Decodificadas as versões de 240p da mesma edição. Sem faixas TimedText adequadas, criadas 663 marcações de letreiros e descrições em PT-BR com IA, tempos aproximados e [créditos](public/legendas-livres/README.md). Só Our Hospitality entre os quatro apareceu na lista verificada da última geração.
- Séries (20%) e formatos curtos (10%). Fontes atualizadas e duas buscas em lote com buscar_series.py, chegando a 60 séries e 28 obras curtas em 36 arquivos. Animal Kingdom linear descartado. The Punisher e The Good Fight por assinatura, The Patient como minissérie e Fatinha de Malhação em 50 capítulos verticais no Globoplay. Pesquisa também fora dos aplicativos sem episódios ordenados em PT-BR com reprodução externa autorizada. Ver [fontes e ofertas](SERIES.md).
- 43 testes passaram. Actions 50071022849 e 50072552908 concluídas com sucesso. As quatro listas públicas coincidem com o checkout, com 486 itens gerais, 397 com resposta de mídia ou manifesto (antes 390/478), 54 legendas e 27.722 marcações conferidas. Zero consultas ao OpenSubtitles na geração final.
- Próxima rodada. Retestar as três mídias ausentes da lista verificada e conferir a sincronia das quatro legendas no aparelho. Priorizar crime e ficção científica, revisar The Play House (1921), Three Ages (1923) e College (1927) por edição e nota. Atualizar as fontes e repetir o lote das 88 obras episódicas, procurando também novos catálogos autorizados.

### Revisão de 08h08 de Brasília

[Publicação eed7c3e](https://github.com/barretospti/iptv-unified-br/actions/runs/50038524391) comparada com 57dea7e. Entraram três filmes, de 61 para 64. Nenhuma série, mininovela ou minissérie nova. Mantidos 32 episódios. A lista geral passou de 476 para 478 entradas. O número com resposta de mídia caiu de 391 para 388. Entre as novidades, só Neighbors apareceu em verificados.m3u. O indicador automático do dia passou de um para três filmes e permaneceu em zero séries. Inclui recuperações de mídia.

Notas confirmadas na [base IMDb](https://datasets.imdbws.com/title.ratings.tsv.gz) de 17/12. Entraram [Neighbors](https://www.imdb.com/title/tt0011508/) (1920, 7,5), [The Scarecrow](https://www.imdb.com/title/tt0011656/) (1920, 7,8) e [The Goat](https://www.imdb.com/title/tt0012224/) (1921, 7,7). São três curtas mudos com 215 marcações descritivas e letreiros adaptados em PT-BR com IA. [Edições e créditos](public/legendas-livres/README.md). Amostragem a cada dois segundos, com sincronia aproximada. Para Neighbors foi decodificada a versão oficial de 240p e o original respondeu HTTP 206, assim como O Garoto e Sherlock Jr. Os outros dois novos filmes foram decodificados a partir dos originais.

Identificado [Astro Boy](https://www.imdb.com/title/tt0375568/) (2009, animação de 94 minutos, 6,3), agora excluído por nota. Reconferido o corte em filmes e filas pessoais. As duas cópias de Scarlet Street (1945) no Commons não apresentaram faixa SRT nas variantes PT-BR, PT, EN, ES, FR e IT consultadas. A busca por The Iron Mask encontrou a mesma edição já pendente.

Atualizadas as fontes e pesquisadas 58 séries e 26 mininovelas ou minisséries em 36 arquivos. Apenas o canal homônimo de Animal Kingdom apareceu. Entraram no [monitoramento](SERIES.md) Goliath, The Undoing e três produções verticais anunciadas pelo Globoplay. Sem mídia externa autorizada com PT-BR localizada. Os 43 testes passaram. As quatro playlists públicas foram comparadas à geração local e as 50 legendas ativas somam 27.059 marcações. O OpenSubtitles registrou zero consultas na publicação.

Na próxima rodada, retestar The Goat e The Scarecrow. Priorizar longas policiais, buscar outra fonte para Scarlet Street e verificar Our Hospitality (1923, tt0014341), The Boat (1921, tt0011984) e The Electric House (1922, tt0013099) no lote local dec17.json. Conferir a oferta vertical de 22/12 após a estreia. O registro de 14/12 às 18h08 foi recuperado do rascunho local nesta rodada e não entra no saldo de hoje.

## 14/12/2026

### Revisão de 18h08 de Brasília

Entraram três filmes e saiu um, saldo de **+2 filmes** (59 para 61). Séries e mininovelas ou minisséries não tiveram acréscimos. Permanecem 32 episódios em VOD. A playlist passou de 527 para 529 itens. A lista com resposta de mídia passou de 365 para 362. Dos três novos filmes, só A Vingança do Cameraman entrou nessa lista. O contador diário automático de cinco filmes e zero séries inclui recuperações de mídia.

A [primeira publicação](https://github.com/barretospti/iptv-unified-br/actions/runs/49390660979) incluiu [O Garoto](https://www.imdb.com/title/tt0012349/) (1921, 8,2) e [A Vingança do Cameraman](https://www.imdb.com/title/tt0001527/) (1912, 7,7). A [segunda](https://github.com/barretospti/iptv-unified-br/actions/runs/49392051936) incluiu [Sherlock Jr.](https://www.imdb.com/title/tt0015324/) (1924, 8,1). As cópias sem áudio foram decodificadas com FFmpeg e amostradas a cada dois segundos. Há 340 marcações com descrições e letreiros adaptados por IA em [PT-BR](public/legendas-livres/README.md). A sincronia é aproximada. Os três curtas de Méliès da rodada anterior responderam HTTP 206 com cabeçalhos de mídia válidos em teste local.

Notas conferidas em 14/12/2026 em [title.ratings do IMDb](https://datasets.imdbws.com/title.ratings.tsv.gz). A [terceira publicação](https://github.com/barretospti/iptv-unified-br/actions/runs/49393037982) retirou [Bahen](https://www.imdb.com/title/tt0139047/) (1941) do catálogo. A base local atualizada indicou 6,9 com 21 votos, enquanto o servidor ainda o mantinha na lista mesmo após revalidação. Mantidos identificador e legenda para reavaliação futura. A geração agora consulta mudanças na base a cada três horas ou em cada push e verifica a versão pelo ETag. A verificação pública passou a rejeitar filmes traduzidos que apareçam nas listas apesar da exclusão registrada por nota.

Após atualizar as fontes, buscar_series.py pesquisou 57 séries e 22 mininovelas ou minisséries em 36 arquivos. Só coincidiu o canal linear Animal Kingdom. Foram adicionados ao [monitoramento](SERIES.md) The Deuce (HBO Max), A Queda da Casa de Usher (Netflix) e Ganhei um Amor de Natal (Globoplay, 51 capítulos anunciados, sete abertos). Sem fonte de reprodução externa autorizada com PT-BR localizada. O primeiro lote fez 65 consultas ao OpenSubtitles. As duas gerações seguintes registraram zero.

Os 43 testes passaram. As quatro listas públicas coincidiram com a geração 8322744 e as 47 legendas ativas somaram 26.844 marcações. Corte confirmado nos filmes e filas pessoais. Seguem 140 candidatos abaixo do corte e 27 pendências no catálogo, 18 delas sem nota confirmada.

Próxima rodada, retestar O Garoto e Sherlock Jr. e procurar longas de crime, suspense e ficção científica. Não repetir as três cópias de Sherlock Jr. já comparadas. A busca por The Lodger, Orlac e Mabuse não trouxe outro longa utilizável no Commons. Continuar por outros acervos autorizados e procurar outra edição de The Iron Mask. Confirmar o funcionamento das legendas no aparelho quando disponível.

### Revisão de 06h01 de Brasília

A [publicação](https://github.com/barretospti/iptv-unified-br/actions/runs/49249421097) acrescentou três filmes, de 56 para 59. A lista geral passou de 524 para 527 entradas. Não houve acréscimo de séries nem de mininovelas ou minisséries. Mantidos os 32 episódios. O total com resposta de mídia passou de 364 para 365 porque Humanity and Paper Balloons voltou a responder. O contador diário de três filmes e zero séries inclui recuperações de mídia. Nenhum dos três novos filmes entrou na lista verificada.

As bases title.basics e title.ratings do IMDb em 14/12/2026 confirmaram os curtas de Georges Méliès [Viagem à Lua](https://www.imdb.com/title/tt0000417/) (1902, 8,1), [O Reino das Fadas](https://www.imdb.com/title/tt0000465/) (1903, 7,3) e [Viagem Através do Impossível](https://www.imdb.com/title/tt0000499/) (1904, 7,4). A cópia de Viagem à Lua termina no resgate, sem desfile. As três cópias de domínio público foram abertas com FFmpeg e receberam 176 marcações descritivas PT-BR de IA com tempos aproximados a partir de amostras de oito segundos. [Créditos e edições](public/legendas-livres/README.md). O novo teste de leitura sequencial de Steamboat Bill Jr. terminou sem erro, copiando o fluxo sem decodificar. Ainda falta conferir sincronia no aparelho.

Após a atualização das fontes, a busca de 56 séries e 20 mininovelas ou minisséries em 36 arquivos só encontrou o canal homônimo de Animal Kingdom. [Ofertas](SERIES.md) de Power Book IV e Godfather of Harlem por assinatura e de Quem é a Verdadeira Herdeira? com 55 capítulos anunciados gratuitamente no Globoplay. Não localizei fonte externa autorizada com legenda PT-BR para estas obras nem para as do [PineDrama](https://support.tiktok.com/pt_BR/using-tiktok/exploring-videos/pinedrama).

Passaram os 41 testes e a conferência do corte 7,0 nos filmes e filas pessoais. As quatro listas públicas e as 45 legendas com 28.286 marcações foram verificadas após a atualização do cache. Os 140 candidatos abaixo do corte e as 27 pendências do catálogo permanecem fora. Sem nova identificação segura entre os 18 sem nota.

Na próxima rodada, priorizar longas policiais e de suspense e retestar os três vídeos. Para [O Garoto](https://www.imdb.com/title/tt0012349/) (1921, 8,2) e [A Vingança do Cameraman](https://www.imdb.com/title/tt0001527/) (1912, 7,7), comparar as duas versões de cada filme em .source-cache/next6.json. Não encontrei SRT no Commons nas seis variantes de idioma consultadas. Verificar letreiros, áudio e edição antes de legendar. The Iron Mask continua sem faixa sincronizada.

### Revisão de 03h02 de Brasília

A [publicação](https://github.com/barretospti/iptv-unified-br/actions/runs/49223543239) passou de 523 para 524 itens e de 55 para 56 filmes. Entrou [Steamboat Bill Jr.](https://www.imdb.com/title/tt0019421/) (1928, IMDb 7,8 nas bases de títulos e avaliações consultadas em 14/12/2026). O corte 7,0 foi reconferido nos filmes e nas filas pessoais. A mídia verificada passou de 362 para 364 itens porque Escravos do Desejo e Fausto voltaram a responder. O contador diário registrou dois filmes e zero séries. Ambos os filmes já estavam no catálogo.

O FFmpeg abriu o vídeo mudo de 70min21s do Commons e a amostragem alcançou o fim. Houve aviso de interrupção na leitura, embora o pedido separado do trecho final tenha recebido HTTP 206. O filme ainda não consta em verificados.m3u. Falta conferir reprodução contínua e sincronia no aparelho. A legenda PT-BR feita com IA tem 90 marcações. Os tempos foram refeitos a partir de quadros a cada três segundos. Os 41 testes passaram. As quatro listas e 42 legendas públicas da revisão d974045 foram conferidas, com 28.110 marcações.

Séries sem acréscimo, com 32 episódios mantidos. Mininovelas e minisséries sem acréscimo. Após atualizar as fontes, buscar_series.py pesquisou 54 séries e 19 títulos curtos ou minisséries em 36 arquivos. O canal linear homônimo de Animal Kingdom ficou de fora. Power Book II e III (MGM+) e Amor Sob Vigilância (Globoplay) entraram no [monitoramento](SERIES.md). Só foram encontradas ofertas em aplicativo, sem fonte externa autorizada com episódios completos em PT-BR.

Na próxima rodada, priorizar longas policiais e de suspense, retestar o vídeo de Steamboat Bill Jr. e revisar The Iron Mask (1929, tt0020030, IMDb 7,0). Este ficou de fora porque a tradução falha no prólogo falado e os últimos tempos da faixa espanhola ultrapassam a edição de 6.186 segundos. Buscar outra faixa ou edição antes de publicar. Manter em espera as obras sem ano, identificação ou nota confirmada.

## 13/12/2026

### Revisão de 23h44 de Brasília

A [publicação](https://github.com/barretospti/iptv-unified-br/actions/runs/49200087767) subiu de 521 para 523 itens e de 53 para 55 filmes. Adicionados dois curtas mudos com legenda descritiva PT-BR criada com IA. [O Grande Roubo do Trem](https://www.imdb.com/title/tt0000439/) (1903, nota 7,2) recebeu 49 marcações e [Convict 13](https://www.imdb.com/title/tt0011071/) (1920, nota 7,1) recebeu 53. Fonte das notas em 13/12/2026 nas bases de títulos e avaliações do IMDb. O filtro 7,0 foi reconferido nas listas públicas de filmes e nas filas de candidatos.

A leitura sequencial com FFmpeg permitiu verificar o fim de Convict 13. A faixa espanhola pertencia a outra duração. Os tempos foram refeitos com amostras de um segundo desta edição. No filme de 1903 a única marcação indicava silêncio. Foram descritas as ações a partir de amostras a cada cinco segundos. Os tempos são aproximados. As 41 legendas públicas foram conferidas com os arquivos locais e os 41 testes passaram. Nenhum dos dois curtas entrou em verificados.m3u. O indicador diário permaneceu em sete filmes e zero séries.

Nenhuma série ou mininovela nova na lista, que manteve 32 episódios. Após atualizar as fontes, foram pesquisadas 52 séries e 18 mininovelas ou minisséries em 36 arquivos. A única coincidência foi o canal homônimo de Animal Kingdom. Acrescentados ao monitoramento The Cleaning Lady, The Affair e duas [novelinhas do Globoplay](SERIES.md). As ofertas de aplicativo continuam separadas da reprodução externa.

Na próxima revisão, priorizar longas de crime e suspense. Verificar sequencialmente os letreiros finais de Steamboat Bill Jr. e a sincronia das legendas no aparelho. A pesquisa de títulos sem nota no catálogo continua pendente quando faltam ano, identificação ou votos.



### Revisão de 20h46 de Brasília

A [publicação](https://github.com/barretospti/iptv-unified-br/actions/runs/49180333533) passou de 520 para 521 itens e de 52 para 53 filmes. Entrou o curta [Steamboat Willie (1928)](https://www.imdb.com/title/tt0019422/), nota 7,4 na base IMDb consultada em 13/12/2026. Testados dois segundos de vídeo e áudio com FFmpeg. A tradução automática PT-BR preserva as 85 marcações espanholas da edição do Commons, inclusive sons e música. Conferidos o histórico da faixa e os créditos. As URLs públicas da lista geral, filmes e séries foram conferidas e as 39 traduções publicadas correspondem aos arquivos locais. O título ainda não consta em verificados.m3u. Contador remoto diário de sete filmes e zero séries. Os 41 testes passaram e os filmes públicos e das filas de legendas atendem ao corte 7,0.

O cruzamento de 36 arquivos após atualizar as fontes não encontrou episódios novos para as 50 séries nem para as 16 mininovelas e minisséries. Há 32 episódios publicados. Animal Kingdom continua sendo um canal homônimo. Acrescentamos à busca Southland, City on a Hill e O Acerto de Contas das Gêmeas Trocadas. As [ofertas](SERIES.md) não fornecem temporadas com reprodução direta autorizada.

Retomar por outras edições de Convict 13 (1920), IMDb 7,1. O vídeo abriu no início, mas o teste do trecho final retornou fim prematuro e os letreiros terminam aos 16min45s de 24min24s. The Great Train Robbery (1903) só tinha uma indicação de filme mudo. The Paleface (1922) ficou abaixo do corte com 6,8. Priorizar longas de suspense e crime, rever a sincronia no aparelho e buscar novas fontes externas com PT-BR.



### Curadoria 70/20/10

A revisão automática segue ativa a cada três horas, com 70% do esforço para filmes, 20% para séries e 10% para mininovelas e minisséries. Na fila de 80 buscas de legenda, a divisão passa a 56, 16 e 8 quando as três filas têm material. Sem candidatos em um grupo, as consultas passam aos demais. Os percentuais orientam o trabalho, sem garantia de igual proporção de publicações.

A [geração do GitHub](https://github.com/barretospti/iptv-unified-br/actions/runs/49164689992) foi de 519 para 520 itens e de 51 para 52 filmes. Entrou [Cops (1922)](https://www.imdb.com/title/tt0013025/), curta de 18 minutos, IMDb 7,5 na base consultada em 13/12. A edição é muda e sem áudio. Conferidos os créditos e o histórico da faixa espanhola e traduzidos os 18 letreiros para PT-BR. O vídeo passou no teste local de dois segundos. Ainda falta testar a sincronia completa no Nova IPTV. O curta não entrou em verificados.m3u e o indicador diário ficou em sete filmes e zero séries. As 140 exclusões da fila de candidatos ficaram abaixo de 7,0.

Às 18h23 de Brasília, as listas públicas de filmes e geral confirmaram o novo título com vínculo único. As 38 traduções publicadas coincidiram com as cópias locais. Sem novos episódios. O cruzamento de 48 séries e 15 mininovelas ou minisséries com 36 arquivos só encontrou o canal homônimo de Animal Kingdom. Os 15 incluem seis minisséries já monitoradas, oito novelinhas do Globoplay e um título da Unisun. Os 41 testes passaram. Na próxima revisão, buscar novas edições de filmes policiais, revisar as fontes de séries e pesquisar catálogos de dramas curtos com reprodução externa autorizada e PT-BR. Manter o aplicativo e o licenciamento separados das mídias disponíveis na playlist.



### Revisão de 17h38 de Brasília

A [publicação](https://github.com/barretospti/iptv-unified-br/actions/runs/49160425755) acrescentou A Princesa das Ostras (1919, IMDb 7,2), de Ernst Lubitsch. A playlist foi de 518 para 519 itens e de 50 para 51 filmes. As séries ficaram em 32 episódios, sem nova série. Conferidos os dois links públicos, a lista de séries e as 37 traduções locais. A edição é muda, sem áudio, com 185 letreiros automáticos PT-BR traduzidos do espanhol. Foram revisados trechos da tradução e testados os dois segundos iniciais localmente. Falta verificar a sessão completa e a exibição no Nova IPTV. O título ainda não consta em verificados.m3u. Contador diário remoto de sete filmes e zero séries.

[29 identificações da fila](REVISAO-IMDB-2026-12-13.md) conferidas com os metadados das edições e as bases IMDb de 13/12. Dessas, 22 ficaram abaixo de 7,0. Na seção de candidatos restaram 140 reprovações por nota e nenhuma pendência de identificação. Os 51 filmes públicos e as duas filas de legendas respeitam o corte. Dracula (1931) apareceu na fila pessoal, sem confirmação de legenda sincronizada. Faust é outra edição do título já publicado. Os 40 testes passaram.

Após atualizar as fontes, a pesquisa passou de 52 a 54 séries, incluindo Sneaky Pete e Black Bird. A única coincidência nos 36 arquivos continua sendo o canal homônimo de Animal Kingdom. Conferir [as ofertas](SERIES.md) separadamente. A busca complementar em arquivos de legendas sem ano não revelou outra edição adequada. Na retomada, procurar faixas abertas para Dracula e The Unholy Three, conferir a revisão original e não publicar as candidatas pessoais. Revisar separadamente as pendências do campo catalogo, sem incluir documentários na meta.

### Busca em outros idiomas a partir das 17h05

Às 17h29 a [segunda publicação](https://github.com/barretospti/iptv-unified-br/actions/runs/49159529445) foi conferida nas URLs públicas. Entraram Detour (1945, com áudio), Male and Female (1919) e Way Down East (1920), os dois últimos sem áudio. Corrigidas duas marcações em Way Down East e revisados 65 trechos do lote, além dos letreiros de A General. Todos os 40 testes passaram.

Saldo entre 54fd3b0 e 906c6e5 de 11 filmes a mais e nenhuma remoção, 39 para 50 filmes no catálogo e 507 para 518 itens. Continuam 32 episódios. Conferidas nas duas listas as 11 adições com 5.483 marcações PT-BR. Testados localmente os dois segundos iniciais dos 11 filmes. Detour, A General e A Viúva Alegre também constam em verificados.m3u. O contador remoto diário marcou sete filmes e zero séries. A meta diária de 50 novidades ainda está aberta. A automação de três horas está ativa. Retomar com novas edições de filmes policiais e outras fontes de séries americanas. Conferir os créditos, a revisão inicial e a licença antes de traduzir. Não repetir os empacotadores temporários. Ainda falta a revisão integral de leitura e sincronização no aparelho.

Na [primeira publicação concluída](https://github.com/barretospti/iptv-unified-br/actions/runs/49158235757) a playlist passou de 507 para 515 itens e de 39 para 47 filmes. Os links principais só refletiram a atualização após a expiração do cache. Conferidos às 17h21 de Brasília os oito vínculos e os arquivos SRT, com 3.913 marcações novas. A General, He Who Gets Slapped, Barbed Wire, Órfãs da Tempestade e A Viúva Alegre estão em edições mudas sem áudio. Woman on the Run, Wife! Be Like a Rose! e Ornamental Hairpin têm áudio. Todos passaram no teste local dos dois segundos iniciais. A General e A Viúva Alegre também passaram na verificação remota. A busca de 52 séries em 36 arquivos após atualizar as fontes não trouxe novos episódios do perfil.

As novas traduções automáticas são do espanhol e italiano do Commons. Removida uma cópia repetida dos 260 letreiros de A Viúva Alegre. O teste de ordem e duplicação de marcações passou para as faixas automáticas. Conferir os créditos e os comentários das revisões de origem ANTES do envio ao GitHub. A revisão espanhola de Ben-Hur e a inglesa de O Inferno de Dante indicam importação do OpenSubtitles. As traduções chegaram a entrar em 78654e0, mas a geração foi cancelada antes da atualização da playlist e os arquivos foram removidos em 84557cd. Os arquivos permanecem no histórico. Não reutilizar essas faixas. Meet John Doe tem créditos de estúdio na faixa francesa. Steamboat Bill Jr. tem letreiros em espanhol só até o minuto 57 de 70. Avaliar outras edições.



### Busca em lote e conferência da publicação

Às 16h27 de Brasília a [terceira publicação](https://github.com/barretospti/iptv-unified-br/actions/runs/49152976243) acrescentou Outubro (1928, mudo) e Sikandar (1941, com áudio) após a pausa indicada pelo servidor. Em Outubro, o último letreiro terminava em zero e foi corrigido. Total da rodada desde bc9475f até 6bbb134 de 19 para 39 filmes, de 487 para 507 itens e 32 episódios sem mudança. Os 20 filmes novos têm IMDb entre 7,0 e 8,0 e 21.518 marcações em legendas automáticas PT-BR. Todos tiveram os dois segundos iniciais decodificados localmente. Os 39 testes passaram. Conferidos nas duas URLs públicas os 20 vínculos únicos e a correspondência dos 20 SRT com os locais. Dois desses filmes em verificados.m3u. O contador remoto do dia permaneceu em quatro filmes e zero séries.

Retomar pela busca de outras edições com legenda aberta e pelo catálogo de suspense e crime. A consulta de faixas inglesas do Commons para os anos de 1920 a 1969 retornou 517 resultados brutos, incluindo material sem relação com cinema. Evitar repetir o lote publicado e não executar novamente o empacotador temporário sobre um catálogo alterado. Revisar as traduções, os tempos e o funcionamento no Nova IPTV. Respeitar o prazo indicado em respostas HTTP 429.

Às 16h17 de Brasília conferi a [segunda publicação em lote](https://github.com/barretospti/iptv-unified-br/actions/runs/49151766144). A lista passou de 27 para 37 filmes e de 495 para 505 itens. Entraram Escravos do Desejo, Love Affair, Nasce uma Estrela, A Grande Jornada, Cyrano de Bergerac, Life with Father, Bahen, Prithvi Vallabh, Humanity and Paper Balloons e The Girl with the Hat Box. A última edição é muda. As outras nove têm áudio. Os dez passaram no teste local de dois segundos. Revistos por falante 700 trechos de Jejum de Amor. Os 39 testes passaram.

Em relação a bc9475f foram 18 filmes adicionais com nota mínima 7,0 e 19.865 marcações PT-BR. As duas listas públicas tinham os 18 títulos uma única vez e os arquivos SRT eram idênticos aos locais. The Big Combo e A Grande Jornada estavam em verificados.m3u. O contador remoto do dia marcava quatro filmes e zero séries. Não somar esses quatro à variação da playlist.

A [primeira rodada em lote](https://github.com/barretospti/iptv-unified-br/actions/runs/49150268640) levou a playlist de 487 a 495 itens e de 19 a 27 filmes. Entraram The Big Combo, The Most Dangerous Game, Jejum de Amor, Marrocos, A Greve, O Fim de São Petersburgo, Fragmento de um Império e The Little Minister. Os quatro últimos são filmes mudos sem faixa de áudio nesta edição. Os oito passaram no teste local dos dois segundos iniciais. Conferidos nas duas playlists públicas os oito vínculos únicos com as legendas e 5.174 marcações. Um dos oito apareceu em verificados.m3u. O contador diário remoto subiu para dois filmes.

As traduções automáticas do inglês estão identificadas na playlist. [Créditos e revisões](public/legendas-livres/README.md). Conferir a leitura e a sincronização completa no Nova IPTV continua pendente. Não distribuir as faixas de O Estranho, Carnival of Souls, Priest of Darkness e The Million Ryo Pot sem esclarecer os créditos de terceiros. Alexander Nevsky tem diálogos além da duração do vídeo. Ivan, o Terrível tem legendas só até o minuto 25.

A busca de 52 séries em 36 arquivos após a atualização das fontes retornou apenas um canal homônimo de Animal Kingdom. Nenhuma série nova do perfil. Naquela rodada, 80% do esforço foi dedicado a filmes. A revisão a cada três horas segue ativa para lotes inteiros mesmo após a meta. Após o GitHub Actions e a atualização do checkout, executar `python -X utf8 verificar_publicacao.py` para conferir as duas playlists e as traduções públicas. A conferência de links e legendas é separada da reprodução de vídeo.


### Traduções abertas para a playlist

Às 15h46 de Brasília, a playlist pública passou de 14 para 19 filmes e de 482 para 487 itens. Conferidos os cinco vídeos com seus links de legenda nas URLs públicas de playlist.m3u e filmes-vod.m3u, sem duplicação. Nenhuma série nova. Os cinco filmes ainda não constavam em verificados.m3u. O contador remoto permaneceu em um filme e zero séries, apesar da reprodução local das amostras.

A [primeira publicação](https://github.com/barretospti/iptv-unified-br/actions/runs/49148142550) incluiu O Gabinete do Dr. Caligari (1920), O Corcunda de Notre Dame (1923) e Sintel (2010). A [segunda publicação](https://github.com/barretospti/iptv-unified-br/actions/runs/49148544026) inclui O Fantasma da Ópera (1925) e O Encouraçado Potemkin (1925). O Corcunda usa uma edição de 100 minutos com 184 letreiros, diferente da edição anterior de 109 minutos com só três marcações. Sintel é um curta com áudio. As outras quatro edições não têm faixa de áudio.

Foram testados os segundos iniciais de cada vídeo com FFmpeg e conferidas 629 marcações nas [traduções PT-BR](public/legendas-livres/README.md) contra os tempos de origem do Commons. O corte IMDb foi verificado na base de 13/12/2026. Os 38 testes passaram. Falta conferir a exibição no Nova IPTV e revisar a leitura ao longo de cada filme.

Próximas revisões devem priorizar adições efetivas na playlist pública. Quando faltar PT-BR, verificar se existe uma faixa aberta que permita tradução, conferir a licença e a edição, traduzir, creditar, testar e publicar. Não reutilizar arquivos pessoais. Examinar [A Greve](https://commons.wikimedia.org/wiki/File:Strike_(1925).webm) e [Marrocos](https://commons.wikimedia.org/wiki/File:Morocco_(1930).webm). Ambos têm nota suficiente e marcações em inglês até o final. Conferir com atenção as diferentes durações de Fragmento de um Império e O Fim de São Petersburgo. A faixa inglesa encontrada para A General tinha só uma marcação.

### Publicação das 15h15 de Brasília

[Aurora (1927)](https://www.imdb.com/title/tt0018455/) entrou na [playlist pública](https://raw.githubusercontent.com/barretospti/iptv-unified-br/main/public/playlist.m3u) e na lista de filmes, que passou de 13 para 14. Nota 8,1 na base IMDb consultada em 13/12. A [edição do Commons](https://commons.wikimedia.org/wiki/File:Sunrise_-_A_Song_of_Two_Humans_(1927).webm) tem 53 marcações PT-BR até 1h31min45s, distribuídas pelos quatro quartos. O filtro anterior exigia 62 marcações. O teste local decodificou dois segundos de áudio e vídeo. Não houve confirmação no verificador remoto para Aurora, portanto a meta automática continua com um filme e zero séries. Os 37 testes passaram. A [publicação](https://github.com/barretospti/iptv-unified-br/actions/runs/49145374726) foi conferida nas URLs públicas.

Também houve reprodução local de amostras de 096, Charada, Fausto, Intolerância, Lábios sem Beijos e McLintock!, que já estavam publicados. A checagem parou no limite HTTP 429. Na próxima rodada, conferir as mídias pendentes e buscar novas edições com PT-BR completo. Não usar as faixas parciais de Cabiria, O Corcunda de Notre Dame e Cosmos Laundromat. Informar primeiro a variação real da playlist pública, separando candidatos e testes locais.

### Rodada de 14h23 de Brasília

O [GitHub Actions](https://github.com/barretospti/iptv-unified-br/actions/runs/49139722740) publicou 481 itens com 352 respostas positivas. Os 36 testes passaram. A meta do dia registra um filme e nenhuma série do perfil. A correção retirou Brasil Hoje, Cute Dudes e ESOcast da contagem sem alterar sua disponibilidade. Nenhum título novo foi confirmado nesta rodada.

Foram comparados 22 títulos e edições com os [dados de títulos e notas do IMDb](https://developer.imdb.com/non-commercial-datasets/) e os metadados do Internet Archive em 13/12/2026. Quatro passaram pelo corte entre os candidatos. Kuroneko e The Collector produziram áudio e vídeo em amostras de dois segundos. The Collector teve um aviso de capítulos. The Hourglass Sanatorium excedeu o tempo de teste local. Os três entraram na seleção pessoal. The Penalty produziu vídeo sem faixa de áudio e está somente entre os candidatos. A sincronia e a permissão de cada edição precisam ser verificadas antes de promover esses filmes à lista pública. O corte foi reconferido nos 13 filmes da playlist e nos 50 da seleção pessoal.

As 52 séries foram cruzadas com 36 arquivos, com uma fonte de automobilismo em cache. Animal Kingdom continua sendo um homônimo alemão. We Own This City e The Old Man foram incluídas em [SERIES.md](SERIES.md) como opções pagas. A [fonte oficial de Sintel](https://durian.blender.org/download/) indica apenas português genérico. Não foi usada como evidência de PT-BR.

Próxima rodada: conferir a edição de The Hourglass Sanatorium, revisar novos identificadores e buscar fontes com licença e sincronização verificáveis. Manter Dracula (1931) pendente até distinguir as duas edições por arquivo.

A [publicação do corte IMDb](https://github.com/barretospti/iptv-unified-br/actions/runs/49121508891) foi conferida com a [base de notas do IMDb](https://developer.imdb.com/non-commercial-datasets/) consultada em 13/12/2026. Dos 40 filmes públicos, 13 permaneceram, nove tinham nota inferior a 7,0 e 18 aguardam nota ou identificação segura. Limite (1931) permaneceu com 7,0. A seleção pessoal foi recomposta com 50 filmes que atingiram o corte. O filtro preserva séries e canais. Os testes locais passaram e os filmes das listas publicadas foram conferidos novamente após a atualização.

Próximo passo: revisar identificações pendentes e buscar novos filmes com nota confirmada e legenda PT-BR. Para a seleção pessoal, não confundir nota com qualidade de reprodução ou sincronia da legenda.

**Busca em lote concluída.** Foram consultadas as 12 referências e mais 38 séries em [SERIES.md](SERIES.md). A seleção tem 47 títulos com assinatura, incluindo um com piloto gratuito, e três sem oferta localizada. Nenhuma temporada gratuita com fonte compatível foi identificada nos 36 arquivos. A revisão a cada três horas verifica o lote inteiro. Próxima etapa: renovar as fontes, executar `python buscar_series.py`, investigar novas ofertas e ampliar a seleção. Não contar o piloto de Bosch, o canal alemão Animal Kingdom nem links de assinatura como séries incorporadas.

**Perfil das séries** — [séries americanas de crime, suspense e drama](SERIES.md), com Breaking Bad como referência. Priorizar temporadas completas. Não preencher a seleção com aulas, documentários ou clipes. Registrar separadamente os títulos que correspondem ao gosto do usuário.

Na [terceira rodada](https://github.com/barretospti/iptv-unified-br/actions/runs/49119521624), a lista chegou a 508 itens e 357 respostas positivas. A meta geral registrou dois filmes e duas séries, mas nenhuma dessas séries corresponde ao perfil novo. Os itens educacionais dessa rodada foram selecionados antes da mudança de preferência. A lista de crime e drama usa cinco canais dedicados e dois temáticos. A pesquisa em 15 fontes não trouxe alternativas para os 20 canais com HTTP 404. Os acessos das três emissoras priorizadas estão em [streaming-oficial.md](streaming-oficial.md).

O [teste local de áudio e vídeo](TESTE-SELECAO.md) confirmou amostras de 50 dos 53 arquivos da seleção pessoal da segunda rodada. A sincronia ainda exige teste.

Na [segunda rodada](https://github.com/barretospti/iptv-unified-br/actions/runs/49118866780), às 11h04 de Brasília. A playlist passou de 451 para 498 itens. Das 51 edições avaliadas, 47 passaram na triagem das faixas PT-BR, com 23 filmes e 24 episódios de oito séries. Apenas dois filmes atingiram também o critério de resposta de mídia. Faltavam 48 filmes e 50 séries na meta. A verificação de mídia continua em rodadas, com pausa no limite HTTP 429. Os 34 testes passaram. A fila pessoal chegou a 50 filmes e três séries. A [primeira rodada](https://github.com/barretospti/iptv-unified-br/actions/runs/49118401191) já tinha 50 filmes.

Dos 98 links retestados localmente, responderam Blitstv, TV Brasil Oeste, O Quilombo é o Meu Lugar e Os Bandeirantes. Houve 20 respostas HTTP 404. Conferir primeiro as páginas oficiais da TV UFG, TV Viçosa e TV Paraense. Não remover canais por falha temporária.

Pendências adicionais incluem testar a playlist no Nova IPTV e procurar novas séries em fontes autorizadas. Conferir o relatório automático para distinguir as adições com resposta de mídia dos arquivos ainda aguardando teste.

1. Download de teste do OpenSubtitles validado no [Actions](https://github.com/barretospti/iptv-unified-br/actions/runs/49116230282). Corrigida a leitura de SRT no Windows.
2. O aparelho com Nova IPTV não apareceu via USB. Retomar pelo teste de Charada (1963) e depois da playlist pessoal. Verificar começo, meio e fim, acentos e troca de faixa. O servidor pessoal só aceita conexões locais. A chave do GitHub não é uma credencial disponível no aparelho.
3. Foram testados localmente 74 endereços com mídia e licença declarada. A seleção pessoal prioriza uma lista editorial de clássicos, correspondência de arquivo, downloads da legenda e qualidade indicada. Downloads indicam popularidade da legenda. A seleção não representa uma nota de crítica. Filmes são separados por título e ano. Cada série entra uma vez na seleção, com os outros episódios na lista completa.
4. Ampliar a oferta de séries com fontes autorizadas. A base inicial sequer alcança 50 séries identificáveis. Não somar episódios, canais lineares ou resultados de busca à meta. Conferir os dados de cada nova fonte antes de incluí-la.
5. Revalidar falhas nas rodadas seguintes. Preservar restrições regionais e registrar substituições. Depois de cada mudança, executar `python -m unittest discover`, conferir a publicação e registrar o próximo passo aqui.

## Operação

O GitHub Actions atualiza as playlists a cada seis horas. A revisão de curadoria no Codex ocorre a cada três horas. A meta de cada dia em Brasília é de 50 filmes e 50 séries distintas com mídia acessível e evidência de legenda PT-BR. Os números podem ficar abaixo da meta.

Execute `python legendas_servidor.py` com sua chave pessoal fornecida no prompt oculto. No player do navegador, abra **Seleção prioritária M3U**. As legendas são obtidas no dispositivo sob demanda, sujeitas à cota. A seleção é renovada a cada geração. Não publicar credenciais, endereços privados ou legendas pessoais.
