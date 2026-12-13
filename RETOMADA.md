# IPTV BR — ordem de trabalho

Leia primeiro [o progresso automático](public/PROGRESSO.md). Cada publicação do GitHub Actions atualiza esse arquivo e o histórico em [meta-diaria.json](public/meta-diaria.json). O Git preserva as rodadas anteriores.

## 13/12/2026

Último ponto de trabalho: [primeira rodada](https://github.com/barretospti/iptv-unified-br/actions/runs/49118401191) com 50 filmes na fila pessoal. Foram retestados localmente 98 links anteriormente sem confirmação, dos quais quatro responderam. A revisão de 51 edições do Wikimedia Commons encontrou 47 faixas que passaram no filtro local de duração. As demais ficam fora enquanto a legenda estiver incompleta. A mídia é verificada em rodadas, com pausa em caso de limite HTTP 429.

Próxima prioridade: testar a playlist no Nova IPTV e procurar novas séries com fontes autorizadas. Conferir o relatório automático para distinguir as adições com resposta de mídia dos arquivos ainda aguardando teste.

1. Download de teste do OpenSubtitles validado no [Actions](https://github.com/barretospti/iptv-unified-br/actions/runs/49116230282). Corrigida a leitura de SRT no Windows.
2. O aparelho com Nova IPTV não apareceu via USB. Retomar pelo teste de Tears of Steel e depois da playlist pessoal. Verificar começo, meio e fim, acentos e troca de faixa. O servidor pessoal só aceita conexões locais. A chave do GitHub não é uma credencial disponível no aparelho.
3. Foram testados localmente 74 endereços com mídia e licença declarada. A seleção pessoal prioriza uma lista editorial de clássicos, correspondência de arquivo, downloads da legenda e qualidade indicada. Downloads indicam popularidade da legenda. A seleção não representa uma nota de crítica. Filmes são separados por título e ano. Cada série entra uma vez na seleção, com os outros episódios na lista completa.
4. Ampliar a oferta de séries com fontes autorizadas. A base inicial sequer alcança 50 séries identificáveis. Não somar episódios, canais lineares ou resultados de busca à meta. Conferir os dados de cada nova fonte antes de incluí-la.
5. Revalidar falhas nas rodadas seguintes. Preservar restrições regionais e registrar substituições. Depois de cada mudança, executar `python -m unittest discover`, conferir a publicação e registrar o próximo passo aqui.

## Operação

O fluxo roda a cada seis horas. A meta de cada dia em Brasília é de 50 filmes e 50 séries distintas com mídia acessível e evidência de legenda PT-BR. Os números podem ficar abaixo da meta.

Execute `python legendas_servidor.py` com sua chave pessoal fornecida no prompt oculto. No player do navegador, abra **Seleção prioritária M3U**. As legendas são obtidas no dispositivo sob demanda, sujeitas à cota. A seleção é renovada a cada geração. Não publicar credenciais, endereços privados ou legendas pessoais.
