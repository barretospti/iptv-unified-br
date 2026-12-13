# IPTV Unified BR

Índice de links públicos de televisão e vídeo, sem hospedar ou retransmitir vídeo. Escopo: TV brasileira e filmes/séries com indicação de áudio ou legenda em português. Catálogo FAST brasileiro incluído, com publicidade original. Sem garantia de disponibilidade geográfica, publicidade ou continuidade do sinal.

## Listas

A playlist principal usa cinco grupos: TV ao vivo, Esportes, Filmes, Séries e Infantil. Os grupos Filmes e Séries podem conter canais lineares (inclusive Kenan & Kel na Pluto TV Brasil) e VOD; canais lineares não permitem escolher episódios. As listas filmes-vod.m3u e series-vod.m3u contêm somente itens sob demanda. A edição brasileira do catálogo FAST não comprova individualmente a faixa de áudio. 

Após a primeira execução bem-sucedida do workflow, os arquivos ficam em `public/` na branch main. Use a URL raw de `public/playlist.m3u` no OpenIPTV.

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

## Execução local
```sh
python -m unittest discover
python build.py
```
