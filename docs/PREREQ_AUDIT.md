# Auditoria de pré-requisitos das 112 missões
Data: 30/12/2026. Branch: `fix-instkickout-0831`.
Conferência de FormID/EditorID contra `tools/uqm/dump_quests.tsv` (dump do FO4Edit): 84/84 base e 28/28 do segundo arquivo conferem.
A coluna **Status** separa o que foi conferido no dump do FO4Edit do que ainda depende de abrir cada quest/diálogo no FO4Edit. Nenhum estágio foi inventado.

| EditorID | Nome | Plugin | requires | stage | not_stage | release | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DN015 | Cambridge Polymer Labs | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS14 | Confidence Man | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS10b | Curtain Call | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| V81_03 | Dependency | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS13 | Diamond City Blues | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS09Mission02 | Emogene Takes a Lover | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| V81_01 | Here Kitty, Kitty | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS02 | Here There Be Monsters | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS19 | Hole in the Wall | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS17 | Human Error | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS01 | Kid in a Fridge | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS11 | Last Voyage of the U.S.S. Constitution | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN079 | Mystery Meat | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DialogueDrumlinDiner | Order Up | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFDiamondCity06 | Out in Left Field | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFDiamondCity01 | Painting the Town | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN101 | Pickman's Gift | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFGoodneighbor02 | Public Knowledge | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN138 | Pull the Plug | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| V81_04 | Short Stories | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS09Mission01 | Special Delivery | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFDiamondCity07 | Story of the Century | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS16 | The Big Dig | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS05B | The Devil's Due | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS13FindPhoto | The Marowski Heist | Fallout4.esm | MS13PaulDies | 50 | 0 | - | regra existente: requires=MS13PaulDies, stage=50, not_stage=0; fonte: dados do repositorio; confirmacao FO4Edit pendente |
| MS09 | The Secret of Cabot House | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS04 | The Silver Shroud | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DialogueGoodneighborRufus | Trouble Brewin' | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN143 | Vault 75 | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| V81_00_Intro | Vault 81 | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN121 | Out of the Fire | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MinRecruit03 | Returning the Favor | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| Min01 | Sanctuary | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN151 | Troubled Waters | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| BoSM04 | A Loose End | Fallout4.esm | BoS302B | 0 | 10 | BoS302B | bloqueia enquanto Tactical Thinking (BoS302B) roda; libera ao concluir; confirmacao FO4Edit pendente |
| BoSM02 | Duty or Dishonor | Fallout4.esm | BoS302B | 0 | 10 | BoS302B | bloqueia enquanto Tactical Thinking (BoS302B) roda; libera ao concluir; confirmacao FO4Edit pendente |
| BoSM01 | The Lost Patrol | Fallout4.esm | BoS302B | 0 | 10 | BoS302B | bloqueia enquanto Tactical Thinking (BoS302B) roda; libera ao concluir; confirmacao FO4Edit pendente |
| RRM01 | Boston After Dark | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| RRR04 | Mercer Safehouse | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| RRR01a | Butcher's Bill | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| RRR01b | Butcher's Bill 2 | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| RRM02 | Memory Interrupted | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| RR301 | Operation Ticonderoga | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| COMCaitQuest | Benign Intervention | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| COMCurieQuest | Emergent Behavior | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| COMMacCreadyQuest | Long Road Ahead | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS07c | Long Time Coming | Fallout4.esm | MQ202 | -1 | 0 | - | regra existente: requires=MQ202, stage=-1, not_stage=0; fonte: dados do repositorio; confirmacao FO4Edit pendente |
| DN054 | Atom Cats | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFDiamondCity03 | Botany Class | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| CZ | The Combat Zone | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MS07 | Detective Case Files | Fallout4.esm | MQ104 | -1 | 0 | - | regra existente: requires=MQ104, stage=-1, not_stage=0; fonte: dados do repositorio; confirmacao FO4Edit pendente |
| FFBunkerHill01 | Fallen Hero | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN070 | Find the Treasures of Jamaica Plain | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFDiamondCity05 | Fly Fishing | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN049 | Galleria | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DogmeatQuest | Greet the Dog | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN083_Barney | Gun Run | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFGoodneighbor03 | Hazardous Material | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFDiamondCity02 | Home Plate | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFGoodneighbor06 | MacCready for Action | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN123 | Meet Ness at the Crash Site | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFDiamondCity08 | Nuka Cola Needs | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFDiamondCity04 | Pool Cleaning | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFBunkerHill03 | Prep School | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFGoodneighbor07 | Recruiting Hancock | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFGoodneighbor04 | The Cleaner | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFBunkerHill02 | Traffic Jam | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| Vault81Tour | Vault 81 Tour | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN053 | Virgil's Cure | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| MQ00MamaMurphy | The Sight | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN050 | Quality Assurance | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DN019JoinCult | A Pillar of the Community | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFDiamondCity09 | Wedding Day | Fallout4.esm | - | 0 | 0 | - | nao recomendada: iniciada pelo Story Manager (FFDiamondCity09QuestNode), nao por dialogo; antes disso a Miss Edna so tem falas da escola; ocultada por IsHiddenQuest; confirmacao FO4Edit pendente |
| FFDiamondCity10 | In Sheep's Clothing | Fallout4.esm | - | 0 | 0 | - | nao recomendada: quest comeca sozinha no fim de jogo e antes disso o alvo e o Danny guarda do portao (so frases genericas); ocultada por IsHiddenQuest; confirmacao FO4Edit pendente |
| MS07a | The Disappearing Act | Fallout4.esm | MQ104 | -1 | 0 | - | regra existente: requires=MQ104, stage=-1, not_stage=0; fonte: dados do repositorio; confirmacao FO4Edit pendente |
| MS07b | The Gilded Grasshopper | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFGoodneighbor01 | The Memory Den | Fallout4.esm | MQ104 | 0 | 50 | - | regra existente: requires=MQ104, stage=0, not_stage=50; fonte: dados do repositorio; confirmacao FO4Edit pendente |
| InstM03 | A House Divided | Fallout4.esm | Inst303 | -1 | 0 | - | regra existente: requires=Inst303, stage=-1, not_stage=0; fonte: dados do repositorio; confirmacao FO4Edit pendente |
| InstM01 | Building a Better Crop | Fallout4.esm | Inst301 | -1 | 0 | - | regra existente: requires=Inst301, stage=-1, not_stage=0; fonte: dados do repositorio; confirmacao FO4Edit pendente |
| InstM02 | Plugging a Leak | Fallout4.esm | Inst303 | -1 | 0 | - | regra existente: requires=Inst303, stage=-1, not_stage=0; fonte: dados do repositorio; confirmacao FO4Edit pendente |
| FFDiamondCityWanted01 | Diamond City's Most Wanted (raiders) | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFDiamondCityWanted04 | Diamond City's Most Wanted (super mutants) | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFDiamondCityWanted07 | Diamond City's Most Wanted (feral ghouls) | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| FFDiamondCity12 | Brother Against Brother | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03_V118_Quest | Brain Dead | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03FarHarborFF01 | Blood Tide | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03FarHarborFF03a | Hull Breach | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03FarHarborFF03b | Hull Breach 2 | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03FarHarborFF03c | Hull Breach 3 | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03FarHarborFF02 | Safe Passage | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03FarHarborM02 | Living on the Edge | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03FarHarborM01 | Rite of Passage | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03FarHarborM03 | The Changing Tide | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03FarHarborS03 | The Great Hunt | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03FarHarborS01 | The Hold Out | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03FarHarborS02 | Turn Back the Fog | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03AcadiaM03 | Data Recovery | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03AcadiaM01 | The Arrival | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03AcadiaM04 | The Price of Memory | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03AcadiaM02 | Hunting the Hunter | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03CoA_FFNucleus03 | Ablutions | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03AtomM02 | The Heretic | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03AtomM01 | Visions in the Fog | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03CoA_FFNucleus01 | The Trial of Brother Devin | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03CoA_FFNucleus02 | Witch Hunt | DLCCoast.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03Acadia_BoS | Search and Destroy | DLCCoast.esm | BoS302B | 0 | 10 | BoS302B | bloqueia enquanto Tactical Thinking (BoS302B) roda; libera ao concluir; confirmacao FO4Edit pendente |
| DLC04MS01 | Cappy in a Haystack | DLCNukaWorld.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC04RaiderKickout | Open Season | DLCNukaWorld.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC04SettlementFF02 | Precious Medals | DLCNukaWorld.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC04MS02 | Trip to the Stars | DLCNukaWorld.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |
| DLC03Acadia_Institute | Forbidden Knowledge | DLCCoast.esm | - | 0 | 0 | - | nao recomendada: quest iniciada por script e Dr. Moseley so aparece depois que ela comeca; ocultada por IsHiddenQuest; confirmacao FO4Edit pendente |
| InstKickOut | Banished from the Institute | Fallout4.esm | - | 0 | 0 | - | sem requisito no JSON; confirmacao FO4Edit pendente |

Total: 112 missões.
