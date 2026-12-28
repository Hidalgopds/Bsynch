"""Hermaniland: the player list, one per line.

    Name | positions (main first) | country | club | decade | overall | style

- Positions, country, club and decade are real: the club is the one the player is best remembered for,
  the decade is roughly their peak. Each player appears once.
- The overall is the game's opinion, not an official number. The six stats come from it, the position and
  the style (see players.py). Style letters: V speed, R dribbling, P passing, T shooting, D defending, F strength.
- To add or fix a player, edit the line. tests/test_hermaniland.py checks the format, repeats and balance.
"""

PLAYERS = """
Lev Yashin|GK|URS|Dynamo Moscow|60s|95|
Gianluigi Buffon|GK|ITA|Juventus|00s|94|
Manuel Neuer|GK|GER|Bayern|10s|94|P
Iker Casillas|GK|ESP|Real Madrid|00s|93|
Peter Schmeichel|GK|DEN|Man United|90s|93|F
Dino Zoff|GK|ITA|Juventus|70s|93|
Gordon Banks|GK|ENG|Stoke City|60s|92|
Oliver Kahn|GK|GER|Bayern|00s|93|F
Edwin van der Sar|GK|NED|Man United|00s|91|P
Petr Čech|GK|CZE|Chelsea|00s|92|
Sepp Maier|GK|GER|Bayern|70s|91|
Thibaut Courtois|GK|BEL|Real Madrid|20s|92|
Alisson Becker|GK|BRA|Liverpool|20s|91|P
Marc-André ter Stegen|GK|GER|Barcelona|10s|89|P
Jan Oblak|GK|SVN|Atlético Madrid|10s|90|
Ederson|GK|BRA|Man City|10s|88|P
Emiliano Martínez|GK|ARG|Aston Villa|20s|88|
David de Gea|GK|ESP|Man United|10s|89|
Keylor Navas|GK|CRC|Real Madrid|10s|88|
Gianluigi Donnarumma|GK|ITA|PSG|20s|89|F
Hugo Lloris|GK|FRA|Tottenham|10s|87|
Víctor Valdés|GK|ESP|Barcelona|00s|86|P
Dida|GK|BRA|AC Milan|00s|88|
Cláudio Taffarel|GK|BRA|Parma|90s|87|
Júlio César|GK|BRA|Inter|00s|88|
José Luis Chilavert|GK|PAR|Vélez|90s|88|T
René Higuita|GK|COL|Atlético Nacional|90s|85|R
Ubaldo Fillol|GK|ARG|River Plate|70s|89|
Sergio Goycochea|GK|ARG|River Plate|90s|84|
Amadeo Carrizo|GK|ARG|River Plate|50s|88|P
Ladislao Mazurkiewicz|GK|URU|Peñarol|60s|87|
Fabien Barthez|GK|FRA|Man United|90s|86|
Peter Shilton|GK|ENG|Nottingham Forest|80s|89|
Ray Clemence|GK|ENG|Liverpool|70s|87|
David Seaman|GK|ENG|Arsenal|90s|86|
Pat Jennings|GK|NIR|Tottenham|70s|88|
Jean-Marie Pfaff|GK|BEL|Bayern|80s|87|
Michel Preud'homme|GK|BEL|Benfica|90s|88|
Rinat Dasayev|GK|URS|Spartak Moscow|80s|88|
Walter Zenga|GK|ITA|Inter|80s|89|
Gianluca Pagliuca|GK|ITA|Inter|90s|87|
Francesco Toldo|GK|ITA|Inter|00s|86|
Andoni Zubizarreta|GK|ESP|Barcelona|90s|86|
Ricardo Zamora|GK|ESP|Real Madrid|30s|90|
Jorge Campos|GK|MEX|Pumas|90s|84|V
Guillermo Ochoa|GK|MEX|América|10s|84|
Claudio Bravo|GK|CHI|Barcelona|10s|85|P
Bruce Grobbelaar|GK|ZIM|Liverpool|80s|84|
Thomas N'Kono|GK|CMR|Espanyol|80s|85|
Tim Howard|GK|USA|Everton|10s|83|
Rafael Dudamel|GK|VEN|Deportivo Cali|90s|80|
Mike Maignan|GK|FRA|AC Milan|20s|88|
Yassine Bounou|GK|MAR|Sevilla|20s|86|
Franco Baresi|CB|ITA|AC Milan|80s|95|DP
Paolo Maldini|LB/CB|ITA|AC Milan|90s|95|D
Franz Beckenbauer|CB/CDM|GER|Bayern|70s|96|PR
Bobby Moore|CB|ENG|West Ham|60s|93|DP
Alessandro Nesta|CB|ITA|AC Milan|00s|93|D
Fabio Cannavaro|CB|ITA|Juventus|00s|93|D
Sergio Ramos|CB/RB|ESP|Real Madrid|10s|92|FT
Virgil van Dijk|CB|NED|Liverpool|20s|91|F
Carles Puyol|CB/RB|ESP|Barcelona|00s|91|DF
Gerard Piqué|CB|ESP|Barcelona|10s|89|P
Daniel Passarella|CB|ARG|River Plate|70s|92|TF
Gaetano Scirea|CB|ITA|Juventus|80s|92|DP
Claudio Gentile|CB/RB|ITA|Juventus|80s|88|D
Giuseppe Bergomi|CB/RB|ITA|Inter|80s|89|D
Alessandro Costacurta|CB|ITA|AC Milan|90s|88|D
Giorgio Chiellini|CB/LB|ITA|Juventus|10s|89|DF
Leonardo Bonucci|CB|ITA|Juventus|10s|87|P
Marcel Desailly|CB/CDM|FRA|AC Milan|90s|91|F
Laurent Blanc|CB|FRA|Man United|90s|88|P
Lilian Thuram|RB/CB|FRA|Juventus|90s|91|DF
Raphaël Varane|CB|FRA|Real Madrid|10s|88|V
Marius Trésor|CB|FRA|Marseille|70s|87|F
William Saliba|CB|FRA|Arsenal|20s|88|V
Ronald Koeman|CB/CDM|NED|Barcelona|90s|90|TP
Jaap Stam|CB|NED|Man United|90s|90|F
Ruud Krol|LB/CB|NED|Ajax|70s|89|P
Frank de Boer|CB/LB|NED|Barcelona|90s|88|P
Matthijs de Ligt|CB|NED|Ajax|20s|85|F
Rio Ferdinand|CB|ENG|Man United|00s|90|VP
John Terry|CB|ENG|Chelsea|00s|90|DF
Nemanja Vidić|CB|SRB|Man United|00s|90|DF
Tony Adams|CB|ENG|Arsenal|90s|88|DF
Billy Wright|CB|ENG|Wolves|50s|87|D
Jamie Carragher|CB/RB|ENG|Liverpool|00s|85|D
Sol Campbell|CB|ENG|Arsenal|00s|87|F
John Stones|CB/CDM|ENG|Man City|20s|86|P
Vincent Kompany|CB|BEL|Man City|10s|88|F
Jan Vertonghen|CB/LB|BEL|Tottenham|10s|85|
Toby Alderweireld|CB/RB|BEL|Tottenham|10s|85|P
Lúcio|CB|BRA|Inter|00s|89|FV
Thiago Silva|CB|BRA|PSG|10s|90|DP
Marquinhos|CB/RB|BRA|PSG|20s|88|V
Aldair|CB|BRA|Roma|90s|87|D
Juan|CB|BRA|Roma|00s|85|D
David Luiz|CB|BRA|Chelsea|10s|84|PT
Éder Militão|CB/RB|BRA|Real Madrid|20s|86|V
Domingos da Guia|CB|BRA|Flamengo|30s|89|R
Luís Pereira|CB|BRA|Palmeiras|70s|87|F
Roberto Ayala|CB|ARG|Valencia|00s|88|D
Walter Samuel|CB|ARG|Inter|00s|88|DF
Oscar Ruggeri|CB|ARG|River Plate|80s|87|F
Roberto Perfumo|CB|ARG|Racing|60s|87|D
Cristian Romero|CB|ARG|Tottenham|20s|87|F
Nicolás Otamendi|CB|ARG|Benfica|10s|85|F
Lisandro Martínez|CB/LB|ARG|Man United|20s|85|P
Diego Godín|CB|URU|Atlético Madrid|10s|89|DF
José Nasazzi|CB/RB|URU|Nacional|30s|88|D
Paolo Montero|CB|URU|Juventus|90s|85|F
Diego Lugano|CB|URU|São Paulo|00s|84|F
Ronald Araújo|CB/RB|URU|Barcelona|20s|85|VF
Elías Figueroa|CB|CHI|Internacional|70s|91|DP
Gary Medel|CB/CDM|CHI|Inter|10s|82|F
Carlos Gamarra|CB|PAR|Corinthians|90s|87|D
Iván Córdoba|CB|COL|Inter|00s|86|V
Mario Yepes|CB|COL|River Plate|00s|84|F
Rafael Márquez|CB/CDM|MEX|Barcelona|00s|87|P
Matthias Sammer|CB/CDM|GER|Dortmund|90s|90|P
Jürgen Kohler|CB|GER|Dortmund|90s|89|DF
Mats Hummels|CB|GER|Dortmund|10s|88|P
Jérôme Boateng|CB|GER|Bayern|10s|88|FP
Karl-Heinz Förster|CB|GER|Stuttgart|80s|87|D
Per Mertesacker|CB|GER|Arsenal|10s|83|F
Antonio Rüdiger|CB|GER|Real Madrid|20s|88|VF
Fernando Hierro|CB/CDM|ESP|Real Madrid|90s|90|TP
Pau Cubarsí|CB|ESP|Barcelona|20s|84|P
David Alaba|CB/LB|AUT|Bayern|10s|88|P
Ernst Happel|CB|AUT|Rapid Wien|50s|86|T
Pepe|CB|POR|Real Madrid|10s|88|FV
Ricardo Carvalho|CB|POR|Chelsea|00s|88|D
Rúben Dias|CB|POR|Man City|20s|88|DF
Germano|CB|POR|Benfica|60s|87|D
Sami Hyypiä|CB|FIN|Liverpool|00s|86|F
Alan Hansen|CB|SCO|Liverpool|80s|88|P
Kalidou Koulibaly|CB|SEN|Napoli|10s|88|FV
Kolo Touré|CB/RB|CIV|Arsenal|00s|85|V
Igor Štimac|CB|CRO|Derby County|90s|83|F
Joško Gvardiol|CB/LB|CRO|Man City|20s|87|F
Milan Škriniar|CB|SVK|Inter|20s|85|D
Kim Min-jae|CB|KOR|Napoli|20s|86|FV
Hong Myung-bo|CB/CDM|KOR|Pohang Steelers|90s|85|P
Fernando Amorebieta|CB|VEN|Athletic Club|10s|78|F
Cafu|RB/RM|BRA|Roma|90s|93|V
Carlos Alberto|RB|BRA|Santos|70s|93|PT
Djalma Santos|RB|BRA|Palmeiras|50s|91|DF
Dani Alves|RB/RM|BRA|Barcelona|10s|91|PR
Leandro|RB|BRA|Flamengo|80s|87|P
Maicon|RB|BRA|Inter|00s|88|FV
Philipp Lahm|RB/LB/CDM|GER|Bayern|10s|92|PD
Berti Vogts|RB|GER|Mönchengladbach|70s|88|D
Manfred Kaltz|RB|GER|Hamburgo|80s|88|P
Joshua Kimmich|RB/CDM/CM|GER|Bayern|20s|89|P
Javier Zanetti|RB/CM/LB|ARG|Inter|00s|91|FR
Nahuel Molina|RB|ARG|Atlético Madrid|20s|82|V
Gary Neville|RB|ENG|Man United|90s|86|D
Kyle Walker|RB|ENG|Man City|10s|86|V
Trent Alexander-Arnold|RB|ENG|Liverpool|20s|87|P
Phil Neal|RB|ENG|Liverpool|70s|86|D
Reece James|RB|ENG|Chelsea|20s|84|P
Mauro Tassotti|RB|ITA|AC Milan|90s|86|D
Gianluca Zambrotta|RB/LB|ITA|Juventus|00s|88|V
Achraf Hakimi|RB/RM|MAR|PSG|20s|89|V
Willy Sagnol|RB|FRA|Bayern|00s|85|P
Manuel Amoros|RB/LB|FRA|Monaco|80s|87|V
Benjamin Pavard|RB/CB|FRA|Bayern|20s|84|D
Jules Koundé|RB/CB|FRA|Barcelona|20s|87|V
Dani Carvajal|RB|ESP|Real Madrid|10s|87|D
Jesús Navas|RB/RM|ESP|Sevilla|10s|85|V
Míchel Salgado|RB|ESP|Real Madrid|00s|84|F
Wim Suurbier|RB|NED|Ajax|70s|86|V
Denzel Dumfries|RB/RM|NED|Inter|20s|84|F
Eric Gerets|RB|BEL|PSV|80s|87|D
João Cancelo|RB/LB|POR|Man City|20s|86|PR
Darijo Srna|RB/RM|CRO|Shakhtar|10s|85|P
Mauricio Isla|RB|CHI|Juventus|10s|82|V
Santiago Arias|RB|COL|PSV|10s|82|V
Roberto Rosales|RB|VEN|Málaga|10s|80|V
Roberto Carlos|LB|BRA|Real Madrid|00s|92|VT
Nílton Santos|LB|BRA|Botafogo|50s|93|PR
Júnior|LB/CM|BRA|Flamengo|80s|89|P
Marcelo|LB|BRA|Real Madrid|10s|89|R
Branco|LB|BRA|Fluminense|90s|85|T
Filipe Luís|LB|BRA|Atlético Madrid|10s|86|P
Alex Sandro|LB|BRA|Juventus|10s|84|F
Giacinto Facchetti|LB|ITA|Inter|60s|93|VF
Antonio Cabrini|LB|ITA|Juventus|80s|89|V
Fabio Grosso|LB|ITA|Palermo|00s|83|T
Federico Dimarco|LB/LM|ITA|Inter|20s|86|P
Paul Breitner|LB/CM|GER|Bayern|70s|91|TP
Andreas Brehme|LB|GER|Inter|90s|89|PT
Bixente Lizarazu|LB|FRA|Bayern|90s|88|V
Patrice Evra|LB|FRA|Man United|00s|87|V
Theo Hernández|LB|FRA|AC Milan|20s|87|VF
Lucas Hernández|LB/CB|FRA|Bayern|20s|85|D
Ashley Cole|LB|ENG|Chelsea|00s|90|VD
Stuart Pearce|LB|ENG|Nottingham Forest|90s|86|FT
Ray Wilson|LB|ENG|Everton|60s|86|D
Andrew Robertson|LB|SCO|Liverpool|10s|87|VP
Kieran Tierney|LB|SCO|Arsenal|20s|82|V
Denis Irwin|LB/RB|IRL|Man United|90s|86|P
Jordi Alba|LB|ESP|Barcelona|10s|88|VP
José Antonio Camacho|LB|ESP|Real Madrid|80s|86|D
Joan Capdevila|LB|ESP|Villarreal|00s|84|
Alejandro Balde|LB|ESP|Barcelona|20s|83|V
Marc Cucurella|LB|ESP|Chelsea|20s|85|D
Giovanni van Bronckhorst|LB/CM|NED|Barcelona|00s|85|T
Fábio Coentrão|LB|POR|Benfica|10s|83|V
Nuno Mendes|LB|POR|PSG|20s|88|V
Silvio Marzolini|LB|ARG|Boca Juniors|60s|88|P
Alberto Tarantini|LB|ARG|River Plate|70s|85|F
Juan Pablo Sorín|LB/LM|ARG|Cruzeiro|00s|86|F
Gabriel Heinze|LB/CB|ARG|Man United|00s|84|F
Nicolás Tagliafico|LB|ARG|Ajax|20s|83|D
Víctor Rodríguez Andrade|CDM/LB|URU|Peñarol|50s|88|D
Alphonso Davies|LB/LM|CAN|Bayern|20s|86|V
Christian Fuchs|LB|AUT|Leicester|10s|80|P
Pervis Estupiñán|LB|ECU|Brighton|20s|82|V
Lothar Matthäus|CM/CDM/CB|GER|Bayern|90s|94|TF
Frank Rijkaard|CDM/CB|NED|AC Milan|90s|92|DF
Claude Makélélé|CDM|FRA|Chelsea|00s|89|D
Patrick Vieira|CDM/CM|FRA|Arsenal|00s|91|FD
N'Golo Kanté|CDM/CM|FRA|Chelsea|10s|90|DV
Didier Deschamps|CDM|FRA|Juventus|90s|87|D
Sergio Busquets|CDM|ESP|Barcelona|10s|90|P
Xabi Alonso|CDM/CM|ESP|Real Madrid|10s|90|P
Rodri|CDM|ESP|Man City|20s|92|PF
Fernando Redondo|CDM|ARG|Real Madrid|90s|90|PR
Javier Mascherano|CDM/CB|ARG|Barcelona|10s|88|D
Néstor Rossi|CDM|ARG|River Plate|50s|87|P
Diego Simeone|CDM/CM|ARG|Atlético Madrid|90s|86|F
Sergio Batista|CDM|ARG|Argentinos Juniors|80s|83|P
Leandro Paredes|CDM|ARG|PSG|20s|82|P
Enzo Fernández|CM/CDM|ARG|Chelsea|20s|85|P
Alexis Mac Allister|CM/CDM|ARG|Liverpool|20s|87|P
Dunga|CDM|BRA|Fiorentina|90s|87|DF
Casemiro|CDM|BRA|Real Madrid|10s|89|DF
Gilberto Silva|CDM|BRA|Arsenal|00s|86|D
Mauro Silva|CDM|BRA|Deportivo|90s|86|D
Emerson|CDM|BRA|Roma|00s|86|F
Fabinho|CDM/RB|BRA|Liverpool|10s|86|D
Clodoaldo|CDM|BRA|Santos|70s|86|P
Zito|CDM|BRA|Santos|60s|88|P
Paulo Roberto Falcão|CM/CDM|BRA|Roma|80s|91|P
Toninho Cerezo|CM|BRA|Atlético Mineiro|80s|88|P
Didi|CM|BRA|Botafogo|50s|93|PT
Gérson|CM|BRA|São Paulo|70s|91|P
Sócrates|CAM/CM|BRA|Corinthians|80s|92|P
Bruno Guimarães|CM/CDM|BRA|Newcastle|20s|86|P
Roy Keane|CDM/CM|IRL|Man United|90s|90|FD
Graeme Souness|CM/CDM|SCO|Liverpool|80s|90|FP
Dave Mackay|CDM|SCO|Tottenham|60s|87|F
Declan Rice|CDM/CM|ENG|Arsenal|20s|88|F
Gennaro Gattuso|CDM|ITA|AC Milan|00s|86|FD
Daniele De Rossi|CDM/CM|ITA|Roma|00s|87|FP
Marco Tardelli|CM/CDM|ITA|Juventus|80s|89|F
Andrea Pirlo|CDM/CM|ITA|AC Milan|00s|92|P
Marco Verratti|CM|ITA|PSG|10s|87|PR
Nicolò Barella|CM|ITA|Inter|20s|87|F
Jorginho|CDM|ITA|Chelsea|10s|84|P
Gianni Rivera|CAM|ITA|AC Milan|60s|92|P
Sandro Mazzola|CAM/ST|ITA|Inter|60s|91|RT
Giancarlo Antognoni|CAM/CM|ITA|Fiorentina|80s|88|P
Franck Ribéry|LW/LM|FRA|Bayern|10s|90|RV
Zinedine Zidane|CAM/CM|FRA|Real Madrid|00s|96|RP
Michel Platini|CAM|FRA|Juventus|80s|95|TP
Alain Giresse|CM/CAM|FRA|Bordeaux|80s|89|P
Jean Tigana|CM/CDM|FRA|Bordeaux|80s|88|V
Luis Fernández|CDM|FRA|PSG|80s|85|F
Paul Pogba|CM|FRA|Juventus|10s|87|FT
Youri Djorkaeff|CAM/ST|FRA|Inter|90s|86|T
Robert Pires|LM/LW|FRA|Arsenal|00s|88|RP
Blaise Matuidi|CM/CDM|FRA|PSG|10s|84|F
Aurélien Tchouaméni|CDM/CB|FRA|Real Madrid|20s|85|DF
Eduardo Camavinga|CM/LB|FRA|Real Madrid|20s|84|R
Raymond Kopa|CAM/RW|FRA|Real Madrid|50s|91|R
Xavi|CM|ESP|Barcelona|10s|94|P
Andrés Iniesta|CM/CAM/LW|ESP|Barcelona|10s|94|RP
Cesc Fàbregas|CM/CAM|ESP|Arsenal|00s|88|P
David Silva|CAM/CM|ESP|Man City|10s|89|P
Pep Guardiola|CDM|ESP|Barcelona|90s|87|P
Luis Enrique|CM/RM|ESP|Barcelona|90s|86|F
Isco|CAM/CM|ESP|Real Madrid|10s|85|R
Thiago Alcântara|CM|ESP|Bayern|10s|87|PR
Marcos Senna|CDM|ESP|Villarreal|00s|85|T
Pedri|CM/CAM|ESP|Barcelona|20s|89|PR
Gavi|CM|ESP|Barcelona|20s|84|F
Luis Suárez Miramontes|CM/CAM|ESP|Inter|60s|92|P
Martín Zubimendi|CDM|ESP|Real Sociedad|20s|85|P
Dani Olmo|CAM/LW|ESP|Barcelona|20s|85|T
Luka Modrić|CM/CAM|CRO|Real Madrid|10s|93|PR
Ivan Rakitić|CM|CRO|Barcelona|10s|87|PT
Zvonimir Boban|CAM/CM|CRO|AC Milan|90s|88|P
Robert Prosinečki|CM/CAM|CRO|Red Star|90s|87|R
Toni Kroos|CM|GER|Real Madrid|10s|92|P
Bastian Schweinsteiger|CM/CDM|GER|Bayern|10s|89|FT
Michael Ballack|CM/CAM|GER|Bayern|00s|90|TF
Günter Netzer|CM/CAM|GER|Mönchengladbach|70s|90|P
Wolfgang Overath|CM/CAM|GER|Köln|70s|89|P
Stefan Effenberg|CM|GER|Bayern|90s|87|FP
Bernd Schuster|CM/CAM|GER|Barcelona|80s|90|PT
Mesut Özil|CAM|GER|Arsenal|10s|88|P
Thomas Müller|CAM/ST/RW|GER|Bayern|10s|89|T
Ilkay Gündogan|CM|GER|Man City|20s|87|PT
Leon Goretzka|CM|GER|Bayern|20s|84|F
Torsten Frings|CDM/RM|GER|Werder Bremen|00s|84|F
Jamal Musiala|CAM/LW|GER|Bayern|20s|88|R
Florian Wirtz|CAM/LW|GER|Leverkusen|20s|88|RP
Fritz Walter|CAM/ST|GER|Kaiserslautern|50s|91|P
Thomas Häßler|CAM/RM|GER|Roma|90s|86|R
Steven Gerrard|CM/CAM|ENG|Liverpool|00s|92|TF
Frank Lampard|CM/CAM|ENG|Chelsea|00s|91|T
Paul Scholes|CM/CAM|ENG|Man United|00s|90|PT
Bobby Charlton|CAM/CM|ENG|Man United|60s|94|T
Duncan Edwards|CDM/CB|ENG|Man United|50s|90|F
Bryan Robson|CM|ENG|Man United|80s|89|F
Paul Gascoigne|CAM/CM|ENG|Tottenham|90s|88|R
Glenn Hoddle|CAM/CM|ENG|Tottenham|80s|88|P
Jude Bellingham|CAM/CM|ENG|Real Madrid|20s|90|FT
James Milner|CM/RB|ENG|Liverpool|10s|82|F
Jordan Henderson|CM/CDM|ENG|Liverpool|10s|84|F
Kevin De Bruyne|CAM/CM|BEL|Man City|10s|92|PT
Enzo Scifo|CAM/CM|BEL|Anderlecht|80s|87|P
Axel Witsel|CDM/CM|BEL|Zenit|10s|83|F
Youri Tielemans|CM|BEL|Leicester|20s|83|T
Yaya Touré|CM/CDM|CIV|Man City|10s|90|FT
Michael Essien|CM/CDM|GHA|Chelsea|00s|88|F
Abedi Pelé|CAM|GHA|Marseille|90s|88|R
Jay-Jay Okocha|CAM|NGA|Bolton|90s|86|R
Seydou Keita|CM|MLI|Barcelona|00s|84|F
Clarence Seedorf|CM/CAM|NED|AC Milan|00s|90|PF
Edgar Davids|CM/CDM|NED|Juventus|90s|89|FV
Johan Neeskens|CM|NED|Ajax|70s|92|FT
Wim van Hanegem|CM|NED|Feyenoord|70s|88|P
Wesley Sneijder|CAM|NED|Inter|10s|89|PT
Rafael van der Vaart|CAM|NED|Tottenham|00s|86|T
Mark van Bommel|CDM|NED|Bayern|00s|85|F
Phillip Cocu|CM/CDM|NED|Barcelona|90s|86|P
Frenkie de Jong|CM/CDM|NED|Barcelona|20s|87|RP
Deco|CAM/CM|POR|Porto|00s|88|PR
Rui Costa|CAM|POR|AC Milan|90s|89|P
João Moutinho|CM|POR|Porto|10s|84|P
Bruno Fernandes|CAM/CM|POR|Man United|20s|88|PT
Bernardo Silva|CM/RW/CAM|POR|Man City|20s|88|RP
Vitinha|CM|POR|PSG|20s|89|PR
João Neves|CM/CDM|POR|PSG|20s|86|D
Mário Coluna|CM|POR|Benfica|60s|89|F
Pavel Nedvěd|LM/CAM|CZE|Juventus|00s|91|TV
Josef Masopust|CM|CZE|Dukla Praga|60s|91|R
Tomáš Rosický|CAM/CM|CZE|Arsenal|00s|85|P
Karel Poborský|RM/RW|CZE|Benfica|90s|84|V
Gheorghe Hagi|CAM/LW|ROU|Galatasaray|90s|91|TR
Michael Laudrup|CAM/ST|DEN|Barcelona|90s|92|PR
Christian Eriksen|CAM/CM|DEN|Tottenham|10s|86|P
Morten Olsen|CB/CDM|DEN|Anderlecht|80s|86|P
Dejan Stanković|CM|SRB|Inter|00s|86|T
Dejan Savićević|CAM/LW|MNE|AC Milan|90s|89|R
Dragan Džajić|LW|SRB|Red Star|60s|90|R
Dragan Stojković|CAM|SRB|Red Star|90s|88|R
Miralem Pjanić|CM/CDM|BIH|Juventus|10s|85|P
Hakan Çalhanoğlu|CDM/CM|TUR|Inter|20s|87|PT
Arda Güler|CAM/RW|TUR|Real Madrid|20s|83|P
Martin Ødegaard|CAM/CM|NOR|Arsenal|20s|88|P
Park Ji-sung|CM/LM|KOR|Man United|00s|84|V
Hidetoshi Nakata|CAM/CM|JPN|Roma|90s|85|P
Shunsuke Nakamura|CAM/RM|JPN|Celtic|00s|84|P
Shinji Kagawa|CAM|JPN|Dortmund|10s|83|R
Juan Román Riquelme|CAM|ARG|Boca Juniors|00s|91|P
Juan Sebastián Verón|CM/CAM|ARG|Lazio|00s|88|P
Pablo Aimar|CAM|ARG|Valencia|00s|87|R
Osvaldo Ardiles|CM|ARG|Tottenham|70s|87|P
Ricardo Bochini|CAM|ARG|Independiente|80s|90|P
Esteban Cambiasso|CDM/CM|ARG|Inter|00s|87|P
Jorge Burruchaga|CM/CAM|ARG|Nantes|80s|86|V
Ángel Di María|RW/LW/RM|ARG|Real Madrid|10s|89|RP
Rodrigo De Paul|CM|ARG|Atlético Madrid|20s|84|F
Ever Banega|CM|ARG|Sevilla|10s|84|P
Obdulio Varela|CDM|URU|Peñarol|50s|90|FD
Juan Alberto Schiaffino|CAM/ST|URU|Peñarol|50s|92|PT
Enzo Francescoli|CAM/ST|URU|River Plate|90s|90|R
Pedro Rocha|CAM/CM|URU|São Paulo|70s|89|T
Federico Valverde|CM/RM|URU|Real Madrid|20s|89|VT
Rodrigo Bentancur|CM|URU|Tottenham|20s|83|P
Arturo Vidal|CM/CDM|CHI|Juventus|10s|88|FT
Jorge Valdivia|CAM|CHI|Palmeiras|10s|82|P
Carlos Valderrama|CAM/CM|COL|Junior|90s|89|P
James Rodríguez|CAM/RW|COL|Real Madrid|10s|87|PT
Freddy Rincón|CM|COL|Corinthians|90s|85|F
Juan Fernando Quintero|CAM|COL|River Plate|10s|82|P
Teófilo Cubillas|CAM/ST|PER|Alianza Lima|70s|91|T
Juan Arango|LM/CAM|VEN|Mallorca|00s|83|T
Tomás Rincón|CDM/CM|VEN|Genoa|10s|79|F
Yeferson Soteldo|LW|VEN|Santos|20s|79|R
Moisés Caicedo|CDM/CM|ECU|Chelsea|20s|87|DF
Luis Antonio Valencia|RM/RB|ECU|Man United|10s|83|VF
Andrés Guardado|LM/CM|MEX|PSV|10s|82|P
Cuauhtémoc Blanco|CAM/ST|MEX|América|90s|85|R
Edson Álvarez|CDM/CB|MEX|Ajax|20s|82|F
Landon Donovan|LM/CAM/ST|USA|LA Galaxy|00s|83|V
Claudio Reyna|CM|USA|Rangers|00s|80|P
Christian Pulisic|RW/LW|USA|AC Milan|20s|84|V
Tim Cahill|CAM/ST|AUS|Everton|00s|82|F
Harry Kewell|LW/LM|AUS|Leeds|00s|83|R
Pelé|CAM/ST|BRA|Santos|60s|98|TR
Diego Maradona|CAM/ST|ARG|Napoli|80s|98|RP
Lionel Messi|RW/CAM/ST|ARG|Barcelona|10s|98|RT
Johan Cruyff|CAM/ST/LW|NED|Ajax|70s|97|RP
Zico|CAM|BRA|Flamengo|80s|94|TP
Kaká|CAM|BRA|AC Milan|00s|91|VR
Rivaldo|CAM/LW|BRA|Barcelona|90s|92|TR
Philippe Coutinho|CAM/LW|BRA|Liverpool|10s|85|T
Lucas Paquetá|CAM/CM|BRA|West Ham|20s|83|R
Tostão|ST/CAM|BRA|Cruzeiro|70s|91|P
Ronaldinho|LW/CAM|BRA|Barcelona|00s|94|RP
Neymar|LW/CAM|BRA|Santos|10s|91|R
Vinícius Júnior|LW|BRA|Real Madrid|20s|90|VR
Garrincha|RW|BRA|Botafogo|60s|94|RV
Jairzinho|RW|BRA|Botafogo|70s|92|VF
Rivellino|LW/CAM|BRA|Corinthians|70s|92|TR
Denílson|LW|BRA|Betis|90s|82|R
Raphinha|LW/RW|BRA|Barcelona|20s|88|T
Rodrygo|RW/LW|BRA|Real Madrid|20s|85|R
Robinho|LW/ST|BRA|Santos|00s|84|R
Cristiano Ronaldo|LW/ST/RW|POR|Real Madrid|10s|97|TV
Luís Figo|RW/RM|POR|Real Madrid|00s|91|RP
Nani|RW/LW|POR|Man United|00s|84|R
Simão Sabrosa|LW/RW|POR|Benfica|00s|84|R
Paulo Futre|LW|POR|Atlético Madrid|80s|87|R
Rafael Leão|LW|POR|AC Milan|20s|86|V
George Best|RW/LW|NIR|Man United|60s|93|RV
Ryan Giggs|LM/LW|WAL|Man United|90s|90|RV
Gareth Bale|RW/LW|WAL|Real Madrid|10s|89|VT
David Beckham|RM/CM|ENG|Man United|90s|89|P
Stanley Matthews|RW|ENG|Blackpool|50s|91|R
Tom Finney|RW/LW|ENG|Preston|50s|90|R
John Barnes|LW/LM|ENG|Liverpool|80s|88|R
Chris Waddle|RW/LW|ENG|Marseille|90s|85|R
Steve McManaman|RM/RW|ENG|Liverpool|90s|84|R
Raheem Sterling|LW/RW|ENG|Man City|10s|86|V
Bukayo Saka|RW|ENG|Arsenal|20s|88|RP
Phil Foden|RW/CAM/LW|ENG|Man City|20s|87|RT
Cole Palmer|CAM/RW|ENG|Chelsea|20s|87|TP
Jadon Sancho|LW/RW|ENG|Dortmund|20s|82|R
Arjen Robben|RW|NED|Bayern|10s|91|VT
Marc Overmars|LW/RW|NED|Arsenal|90s|87|V
Rob Rensenbrink|LW|NED|Anderlecht|70s|89|R
Johnny Rep|RW/ST|NED|Ajax|70s|86|T
Piet Keizer|LW|NED|Ajax|70s|87|R
Cody Gakpo|LW/ST|NED|Liverpool|20s|85|T
Hristo Stoichkov|LW/ST|BUL|Barcelona|90s|92|TV
Eden Hazard|LW/CAM|BEL|Chelsea|10s|90|R
Dries Mertens|LW/ST|BEL|Napoli|10s|86|T
Jan Ceulemans|CAM/ST|BEL|Brugge|80s|88|F
Jérémy Doku|LW/RW|BEL|Man City|20s|83|RV
Pierre Littbarski|RW/CAM|GER|Köln|80s|87|R
Jürgen Grabowski|RW/RM|GER|Frankfurt|70s|87|P
Helmut Rahn|RW|GER|Rot-Weiss Essen|50s|88|T
Marco Reus|LW/CAM|GER|Dortmund|10s|87|TV
Leroy Sané|LW/RW|GER|Bayern|20s|84|V
Serge Gnabry|RW/LW|GER|Bayern|20s|84|V
Hasan Salihamidžić|RM/RB|BIH|Bayern|00s|82|F
Bruno Conti|RW/RM|ITA|Roma|80s|88|R
Roberto Donadoni|RM/LM|ITA|AC Milan|90s|87|R
Federico Chiesa|RW/LW|ITA|Juventus|20s|83|V
Khvicha Kvaratskhelia|LW|GEO|Napoli|20s|88|R
Francisco Gento|LW|ESP|Real Madrid|50s|92|V
Amancio|RW/ST|ESP|Real Madrid|60s|88|R
Joaquín|RW/RM|ESP|Betis|00s|84|R
Pedro|RW/LW|ESP|Barcelona|10s|85|T
Lamine Yamal|RW|ESP|Barcelona|20s|90|RP
Nico Williams|LW|ESP|Athletic Club|20s|86|V
Mohamed Salah|RW|EGY|Liverpool|20s|91|TV
Sadio Mané|LW/ST|SEN|Liverpool|10s|90|VF
Riyad Mahrez|RW|ALG|Man City|10s|87|R
Rabah Madjer|RW/ST|ALG|Porto|80s|87|T
Hakim Ziyech|RW/CAM|MAR|Ajax|10s|84|P
Omar Sívori|CAM/ST|ARG|Juventus|50s|92|RT
Ezequiel Lavezzi|LW/ST|ARG|Napoli|10s|84|V
Claudio Caniggia|LW/ST|ARG|River Plate|90s|86|V
René Houseman|RW|ARG|Huracán|70s|87|R
Oreste Corbatta|RW|ARG|Racing|50s|86|R
Ariel Ortega|CAM/RW|ARG|River Plate|90s|86|R
Alcides Ghiggia|RW|URU|Peñarol|50s|89|V
Alexis Sánchez|LW/ST|CHI|Arsenal|10s|88|TR
Luis Díaz|LW|COL|Liverpool|20s|86|V
Juan Guillermo Cuadrado|RM/RB/RW|COL|Juventus|10s|85|RV
Son Heung-min|LW/ST|KOR|Tottenham|20s|88|TV
Takefusa Kubo|RW/CAM|JPN|Real Sociedad|20s|83|R
Kaoru Mitoma|LW|JPN|Brighton|20s|83|R
Hirving Lozano|RW/LW|MEX|PSV|10s|82|V
Ousmane Dembélé|RW/ST|FRA|PSG|20s|90|RV
Kylian Mbappé|LW/ST|FRA|PSG|20s|92|VT
Kingsley Coman|LW/RW|FRA|Bayern|20s|84|V
David Ginola|LW/LM|FRA|Tottenham|90s|86|R
Michael Olise|RW/CAM|FRA|Bayern|20s|88|RP
Ronaldo Nazário|ST|BRA|Inter|90s|96|VT
Romário|ST|BRA|PSV|90s|94|TR
Careca|ST|BRA|Napoli|80s|89|TV
Bebeto|ST|BRA|Deportivo|90s|88|T
Adriano|ST|BRA|Inter|00s|88|FT
Leônidas|ST|BRA|Flamengo|30s|91|T
Vavá|ST|BRA|Vasco da Gama|50s|88|TF
Luís Fabiano|ST|BRA|Sevilla|00s|85|T
Roberto Firmino|ST/CAM|BRA|Liverpool|10s|86|P
Hulk|ST/RW|BRA|Porto|10s|85|FT
Gabriel Jesus|ST/RW|BRA|Arsenal|20s|82|R
Alfredo Di Stéfano|ST/CAM|ARG|Real Madrid|50s|96|TP
Gabriel Batistuta|ST|ARG|Fiorentina|90s|92|TF
Mario Kempes|ST/CAM|ARG|Valencia|70s|92|TF
Hernán Crespo|ST|ARG|Parma|00s|89|T
Sergio Agüero|ST|ARG|Man City|10s|91|TR
Carlos Tevez|ST|ARG|Boca Juniors|00s|88|FR
Gonzalo Higuaín|ST|ARG|Napoli|10s|88|T
Diego Milito|ST|ARG|Inter|00s|87|T
Martín Palermo|ST|ARG|Boca Juniors|00s|85|F
Jorge Valdano|ST|ARG|Real Madrid|80s|85|F
Ángel Labruna|ST|ARG|River Plate|40s|91|T
Adolfo Pedernera|ST/CAM|ARG|River Plate|40s|91|P
José Manuel Moreno|CAM/ST|ARG|River Plate|40s|92|R
Lautaro Martínez|ST|ARG|Inter|20s|89|T
Julián Álvarez|ST/CAM|ARG|Atlético Madrid|20s|88|TF
Javier Saviola|ST|ARG|River Plate|00s|84|R
Paulo Dybala|ST/CAM|ARG|Juventus|10s|87|T
Luis Suárez|ST|URU|Barcelona|10s|92|TR
Edinson Cavani|ST|URU|PSG|10s|89|TF
Diego Forlán|ST|URU|Atlético Madrid|10s|88|T
Fernando Morena|ST|URU|Peñarol|70s|87|T
Alberto Spencer|ST|ECU|Peñarol|60s|89|F
Enner Valencia|ST|ECU|Fenerbahçe|20s|81|V
Darwin Núñez|ST|URU|Benfica|20s|82|V
Iván Zamorano|ST|CHI|Inter|90s|87|F
Marcelo Salas|ST|CHI|Lazio|90s|87|T
Eduardo Vargas|ST|CHI|Napoli|10s|80|V
Radamel Falcao|ST|COL|Atlético Madrid|10s|89|T
Faustino Asprilla|ST|COL|Parma|90s|85|V
Arnoldo Iguarán|ST|COL|Millonarios|80s|82|T
Hugo Sánchez|ST|MEX|Real Madrid|80s|91|T
Javier Hernández|ST|MEX|Man United|10s|83|T
Raúl Jiménez|ST|MEX|Wolves|20s|82|F
Salomón Rondón|ST|VEN|Zenit|10s|81|F
Josef Martínez|ST|VEN|Atlanta United|10s|81|T
Giovanni Savarese|ST|VEN|NY MetroStars|90s|77|T
Paolo Guerrero|ST|PER|Corinthians|10s|82|F
Claudio Pizarro|ST|PER|Werder Bremen|00s|85|T
Roque Santa Cruz|ST|PAR|Blackburn|00s|82|F
Marco Etcheverry|CAM|BOL|DC United|90s|83|P
Clint Dempsey|ST/CAM|USA|Fulham|10s|82|T
Dwight Yorke|ST|TRI|Man United|90s|85|R
Marco van Basten|ST|NED|AC Milan|80s|95|TR
Ruud Gullit|CAM/ST/CM|NED|AC Milan|80s|93|FR
Dennis Bergkamp|ST/CAM|NED|Arsenal|90s|91|RP
Robin van Persie|ST|NED|Arsenal|10s|89|T
Ruud van Nistelrooy|ST|NED|Man United|00s|90|T
Patrick Kluivert|ST|NED|Barcelona|90s|87|F
Klaas-Jan Huntelaar|ST|NED|Schalke|10s|85|T
Wim Kieft|ST|NED|PSV|80s|84|F
Gerd Müller|ST|GER|Bayern|70s|95|T
Jürgen Klinsmann|ST|GER|Inter|90s|90|TV
Karl-Heinz Rummenigge|ST/RW|GER|Bayern|80s|93|TR
Rudi Völler|ST|GER|Roma|80s|88|T
Uwe Seeler|ST|GER|Hamburgo|60s|91|TF
Miroslav Klose|ST|GER|Bayern|00s|88|TF
Oliver Bierhoff|ST|GER|AC Milan|90s|84|F
Lukas Podolski|LW/ST|GER|Köln|00s|85|T
Mario Gómez|ST|GER|Bayern|10s|85|F
Uli Hoeneß|RW/ST|GER|Bayern|70s|86|V
Kai Havertz|ST/CAM|GER|Arsenal|20s|84|P
Paolo Rossi|ST|ITA|Juventus|80s|91|T
Roberto Baggio|CAM/ST|ITA|Juventus|90s|94|RT
Alessandro Del Piero|ST/CAM|ITA|Juventus|90s|91|TR
Francesco Totti|CAM/ST|ITA|Roma|00s|91|PT
Christian Vieri|ST|ITA|Inter|90s|89|FT
Filippo Inzaghi|ST|ITA|AC Milan|00s|87|T
Luca Toni|ST|ITA|Fiorentina|00s|86|F
Gianluca Vialli|ST|ITA|Sampdoria|90s|87|F
Gianfranco Zola|CAM/ST|ITA|Chelsea|90s|88|RT
Gigi Riva|ST/LW|ITA|Cagliari|70s|92|T
Giuseppe Meazza|ST/CAM|ITA|Inter|30s|94|TR
Silvio Piola|ST|ITA|Lazio|30s|89|T
Antonio Di Natale|ST|ITA|Udinese|10s|86|T
Salvatore Schillaci|ST|ITA|Juventus|90s|84|T
Thierry Henry|ST/LW|FRA|Arsenal|00s|94|VT
Eric Cantona|ST/CAM|FRA|Man United|90s|90|PT
Jean-Pierre Papin|ST|FRA|Marseille|90s|89|T
Just Fontaine|ST|FRA|Reims|50s|91|T
Karim Benzema|ST|FRA|Real Madrid|20s|92|TP
David Trezeguet|ST|FRA|Juventus|00s|88|T
Antoine Griezmann|ST/CAM/RW|FRA|Atlético Madrid|10s|89|PT
Olivier Giroud|ST|FRA|AC Milan|10s|85|F
Raúl González|ST|ESP|Real Madrid|00s|91|TP
David Villa|ST/LW|ESP|Valencia|10s|89|T
Fernando Torres|ST|ESP|Liverpool|00s|88|VT
Emilio Butragueño|ST|ESP|Real Madrid|80s|89|RT
Telmo Zarra|ST|ESP|Athletic Club|50s|90|TF
Diego Costa|ST|ESP|Atlético Madrid|10s|85|F
Álvaro Morata|ST|ESP|Atlético Madrid|20s|83|F
Fernando Llorente|ST|ESP|Athletic Club|10s|82|F
Ferran Torres|LW/ST|ESP|Barcelona|20s|83|T
Eusébio|ST/RW|POR|Benfica|60s|95|TV
Pauleta|ST|POR|PSG|00s|84|T
Nuno Gomes|ST|POR|Benfica|00s|83|T
Fernando Gomes|ST|POR|Porto|80s|88|T
Alan Shearer|ST|ENG|Newcastle|90s|91|TF
Gary Lineker|ST|ENG|Leicester|80s|90|TV
Wayne Rooney|ST/CAM|ENG|Man United|00s|90|FT
Jimmy Greaves|ST|ENG|Tottenham|60s|92|T
Geoff Hurst|ST|ENG|West Ham|60s|87|F
Kevin Keegan|ST/RW|ENG|Liverpool|70s|90|V
Michael Owen|ST|ENG|Liverpool|00s|88|V
Robbie Fowler|ST|ENG|Liverpool|90s|86|T
Teddy Sheringham|ST/CAM|ENG|Man United|90s|84|P
Harry Kane|ST/CAM|ENG|Tottenham|20s|91|TP
Peter Crouch|ST|ENG|Liverpool|00s|81|F
Kenny Dalglish|ST/CAM|SCO|Liverpool|80s|92|PT
Denis Law|ST|SCO|Man United|60s|91|T
Ian Rush|ST|WAL|Liverpool|80s|90|T
Mark Hughes|ST|WAL|Man United|80s|86|F
John Charles|ST/CB|WAL|Juventus|50s|90|F
Robbie Keane|ST|IRL|Tottenham|00s|84|R
Didier Drogba|ST|CIV|Chelsea|00s|90|FT
Samuel Eto'o|ST/RW|CMR|Barcelona|00s|92|TV
Roger Milla|ST|CMR|Saint-Étienne|90s|87|T
George Weah|ST|LBR|AC Milan|90s|92|VF
Nwankwo Kanu|ST/CAM|NGA|Arsenal|90s|84|R
Victor Osimhen|ST|NGA|Napoli|20s|87|VF
Asamoah Gyan|ST|GHA|Udinese|10s|82|V
Salif Keïta|ST/LW|MLI|Saint-Étienne|70s|88|R
Frédéric Kanouté|ST|MLI|Sevilla|00s|85|F
Emmanuel Adebayor|ST|TOG|Arsenal|00s|83|F
Pierre-Emerick Aubameyang|ST/LW|GAB|Dortmund|10s|86|V
Robert Lewandowski|ST|POL|Bayern|20s|93|T
Grzegorz Lato|RW/ST|POL|Stal Mielec|70s|88|V
Zbigniew Boniek|ST/CAM|POL|Juventus|80s|90|V
Kazimierz Deyna|CAM/CM|POL|Legia|70s|90|P
Erling Haaland|ST|NOR|Man City|20s|92|TF
Ole Gunnar Solskjær|ST|NOR|Man United|90s|84|T
Tore André Flo|ST|NOR|Chelsea|90s|80|F
Zlatan Ibrahimović|ST|SWE|AC Milan|10s|92|FT
Henrik Larsson|ST|SWE|Celtic|00s|88|T
Gunnar Nordahl|ST|SWE|AC Milan|50s|91|FT
Nils Liedholm|CM/CAM|SWE|AC Milan|50s|90|P
Alexander Isak|ST|SWE|Newcastle|20s|87|VR
Viktor Gyökeres|ST|SWE|Sporting CP|20s|87|FT
Fredrik Ljungberg|RM/LM|SWE|Arsenal|00s|85|V
Brian Laudrup|RW/ST|DEN|Rangers|90s|87|R
Preben Elkjær|ST|DEN|Verona|80s|88|F
Allan Simonsen|RW/ST|DEN|Mönchengladbach|70s|88|R
Ferenc Puskás|ST/CAM|HUN|Real Madrid|50s|96|T
Sándor Kocsis|ST|HUN|Honvéd|50s|92|T
Nándor Hidegkuti|CAM/ST|HUN|MTK|50s|90|P
József Bozsik|CDM/CM|HUN|Honvéd|50s|90|P
Flórián Albert|ST/CAM|HUN|Ferencváros|60s|89|R
Dominik Szoboszlai|CM/CAM/RM|HUN|Liverpool|20s|86|T
Davor Šuker|ST|CRO|Real Madrid|90s|89|T
Mario Mandžukić|ST/LW|CRO|Juventus|10s|85|F
Ivan Perišić|LW/LM|CRO|Inter|10s|85|F
Edin Džeko|ST|BIH|Roma|10s|86|F
Predrag Mijatović|ST/LW|MNE|Real Madrid|90s|87|T
Savo Milošević|ST|SRB|Aston Villa|90s|82|F
Dušan Vlahović|ST|SRB|Juventus|20s|83|F
Dimitar Berbatov|ST|BUL|Tottenham|00s|86|R
Andriy Shevchenko|ST|UKR|AC Milan|00s|92|TV
Oleg Blokhin|LW/ST|URS|Dynamo Kyiv|70s|91|V
Igor Belanov|ST|URS|Dynamo Kyiv|80s|86|V
Serhiy Rebrov|ST|UKR|Dynamo Kyiv|90s|84|T
Andrey Arshavin|LW/CAM|RUS|Zenit|00s|85|R
Hakan Şükür|ST|TUR|Galatasaray|90s|85|F
Arda Turan|LM/LW|TUR|Atlético Madrid|10s|85|R
Jan Koller|ST|CZE|Dortmund|00s|82|F
Milan Baroš|ST|CZE|Liverpool|00s|82|V
Marek Hamšík|CM/CAM|SVK|Napoli|10s|86|T
Matthias Sindelar|ST/CAM|AUT|Austria Wien|30s|91|R
Hans Krankl|ST|AUT|Barcelona|70s|87|T
Marko Arnautović|ST/LW|AUT|Inter|20s|81|F
Jari Litmanen|CAM/ST|FIN|Ajax|90s|88|P
Eiður Guðjohnsen|ST/CAM|ISL|Chelsea|00s|83|R
Angelos Charisteas|ST|GRE|Werder Bremen|00s|79|F
Georgios Karagounis|CM/CAM|GRE|Panathinaikos|00s|83|P
Cha Bum-kun|ST/RW|KOR|Frankfurt|80s|87|V
Kazuyoshi Miura|ST|JPN|Tokyo Verdy|90s|82|R
Ali Daei|ST|IRN|Hertha|90s|84|F
Mehdi Taremi|ST|IRN|Porto|20s|82|T
Mohamed Aboutrika|CAM/ST|EGY|Al Ahly|00s|86|P
Hossam Hassan|ST|EGY|Al Ahly|90s|83|T
""".strip()
