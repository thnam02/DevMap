# B1c frozen pair lists, all 12 projects

Written 2026-12-23T02:42:23Z from `results/b1c/PROJECT/pairs.json` and `PAIRS.md` (unchanged). Each list was frozen by `b1c.py freeze` from its walk (B1C_PREREG.md: core of 50 eligible pairs, then the breaking extension up to 15 breaking pairs or 200 candidates). Plain runs only; no tool result is in this file.

dask and sympy: frozen from the PC walk on 22 December; by the amendment of 23 December their plain runs are being redone on the cloud for exactly these pairs, whether a pair is breaking will be taken from the cloud runs, and any pair whose status differs will be listed in B1C_PREREG.md before any tool runs on the project (sympy started 02:35Z; dask after its equivalence check).

| project | pairs | core | extension | breaking in S | candidates examined | ineligible (replaced) | stop | frozen at | machine | pairs.json sha256 (commit) |
|---|---|---|---|---|---|---|---|---|---|---|
| datasette | 55 | 50 | 5 | 15 | 67 | 0 | 15 breaking pairs reached at rank 66 | 2026-12-22T03:45:00Z | cloud | `4b221fdc12c3` (c1860d45) |
| loguru | 57 | 50 | 7 | 15 | 94 | 0 | 15 breaking pairs reached at rank 93 | 2026-12-22T03:45:00Z | cloud | `1b95b9e47809` (05b9555e) |
| pvlib | 55 | 50 | 5 | 12 | 200 | 112 | 200 candidates examined (rank 199) | 2026-12-22T05:51:18Z | cloud | `5196f732cde7` (b5355ed9) |
| pygments | 57 | 50 | 7 | 15 | 118 | 0 | 15 breaking pairs reached at rank 117 | 2026-12-22T05:51:18Z | cloud | `8f5a70433ff9` (47c8abe3) |
| pylint | 52 | 50 | 2 | 15 | 53 | 0 | 15 breaking pairs reached at rank 52 | 2026-12-22T03:45:00Z | cloud | `44ec212d6da4` (28c7515f) |
| seaborn | 51 | 50 | 1 | 15 | 56 | 0 | 15 breaking pairs reached at rank 55 | 2026-12-22T03:45:00Z | cloud | `96ddc5355c0a` (980e5d21) |
| sphinx | 51 | 50 | 1 | 15 | 57 | 0 | 15 breaking pairs reached at rank 56 | 2026-12-22T03:45:00Z | cloud | `f4611b63cb6c` (d9f92f00) |
| sqlalchemy | 56 | 50 | 6 | 15 | 64 | 0 | 15 breaking pairs reached at rank 63 | 2026-12-22T08:46:25Z | cloud | `9c0cf4c3bc83` (fcfdd4d5) |
| sqlglot | 57 | 50 | 7 | 15 | 73 | 0 | 15 breaking pairs reached at rank 72 | 2026-12-22T05:51:18Z | cloud | `2a8f8be818fa` (f98a1397) |
| xarray | 56 | 50 | 6 | 15 | 81 | 0 | 15 breaking pairs reached at rank 80 | 2026-12-22T08:46:25Z | cloud | `801a85925d13` (4d0675c0) |
| dask | 58 | 50 | 8 | 15 | 98 | 0 | 15 breaking pairs reached at rank 97 | 2026-12-22T20:56:48Z | PC walk; moving to the cloud (amendment of 23 Dec) | `2eab0f0d23a3` (25522dac) |
| sympy | 52 | 50 | 2 | 15 | 56 | 0 | 15 breaking pairs reached at rank 55 | 2026-12-22T20:56:48Z | PC walk; moving to the cloud (amendment of 23 Dec) | `ddd9cd30bbfd` (767b416e) |
| **all** | 657 | 600 | 57 | 177 | | | | | | |

## B1c pair list: datasette (frozen)

Walk from 158c88f259f5f811bd767c9ca101c636548260b9; history rule; stop: 15 breaking pairs reached at rank 66; candidates examined 67; core 50 pairs; extension 5 breaking pairs; breaking pairs in all 15; ineligible (replaced) 0.

| part | rank | parent | commit | breaking in S |
|---|---|---|---|---|
| core | 0 | 35232b5c378f2186f77a98a2604f1fabb5a180ca | 158c88f259f5f811bd767c9ca101c636548260b9 | no |
| core | 1 | c01e95f3bde22e43eb0cc293caff0757e61b5f90 | 35232b5c378f2186f77a98a2604f1fabb5a180ca | no |
| core | 2 | bf348a22fc04fc7fc17674b6c3533b7d62b01ad0 | c01e95f3bde22e43eb0cc293caff0757e61b5f90 | yes |
| core | 3 | 59618371e9c2de7abeb866d14a100b976f0ba157 | bf348a22fc04fc7fc17674b6c3533b7d62b01ad0 | no |
| core | 4 | 5de0c1724e0490733d7fe5b99f389d17b279cdee | 59618371e9c2de7abeb866d14a100b976f0ba157 | no |
| core | 5 | d06737b6f4029631b4f0b09c4bd54f0a28aa7366 | 5de0c1724e0490733d7fe5b99f389d17b279cdee | no |
| core | 6 | 6473a7ecb089e50fddcc1a4286815f4e64c53511 | d06737b6f4029631b4f0b09c4bd54f0a28aa7366 | no |
| core | 7 | c899beaebee739350bcd18cb36cd1bd3b2712f7a | f6d0f9bd38207ded24ab3ee41e3e0d85be31b338 | no |
| core | 8 | 3ae092896d59887c39def82e6e49ec39e143f358 | c899beaebee739350bcd18cb36cd1bd3b2712f7a | no |
| core | 9 | 5d9a74f370bca53cc073e5970ce5ef1439938069 | 3ae092896d59887c39def82e6e49ec39e143f358 | no |
| core | 10 | 01bf476d51ecafa5cc8bc239a2bc802ca99edc6f | 5d9a74f370bca53cc073e5970ce5ef1439938069 | no |
| core | 11 | 4904249025472b8d1e83285edc2e953d5c51173b | 01bf476d51ecafa5cc8bc239a2bc802ca99edc6f | no |
| core | 12 | 577aeb73f06ec48df630e75af47713bf029fc0c8 | f8e8e65af7403666f227bb6f0d523bcf2d1e11aa | no |
| core | 13 | c280c47424e87019376f534fbd349fd1a55d53a3 | 577aeb73f06ec48df630e75af47713bf029fc0c8 | no |
| core | 14 | 4d0a2f2e84612611b2a8099b1fdda101316cc205 | c280c47424e87019376f534fbd349fd1a55d53a3 | no |
| core | 15 | c7944fc454c9c7014719cfd6dc3dbb76f4841a9b | 4d0a2f2e84612611b2a8099b1fdda101316cc205 | yes |
| core | 16 | 7403ae68bb0e1c39f2ff1927953d2775b932b9d3 | bdaa8cc76cc69b4016747cc04f0ec50b418fbb7b | no |
| core | 17 | bdc973174096cae350ddaa733a10ed8b3ffd970b | 7403ae68bb0e1c39f2ff1927953d2775b932b9d3 | no |
| core | 18 | e78b8a2e6ac69310c06fdacc6ca0a6ab309ffe0b | 3e018bb1b571cef87c67ae718a5472f23d6b3c6f | no |
| core | 19 | 0337fba234bf574629d56be631468ea060495fa0 | e78b8a2e6ac69310c06fdacc6ca0a6ab309ffe0b | no |
| core | 20 | 12b25affb55c124da21d0b1ee58bba2f00b9bcb3 | 0337fba234bf574629d56be631468ea060495fa0 | no |
| core | 21 | eb6c2b96b9e3e96d119997c9ec8316dba168ea75 | 12b25affb55c124da21d0b1ee58bba2f00b9bcb3 | no |
| core | 22 | e889403d3bbe143854262682161c98a57bdb6594 | eb6c2b96b9e3e96d119997c9ec8316dba168ea75 | yes |
| core | 23 | 481df7ff6d78a8ccf919984d27f27201b081bd53 | e889403d3bbe143854262682161c98a57bdb6594 | no |
| core | 24 | 8b7c942d5e5ada887aa89c4d58567af39d5a3e07 | 2ffd8a860e84ff58922e633c8e85e9a8e088ca93 | no |
| core | 25 | 591b909a4d216ed76d3c775484df52b54e89dc74 | 8b7c942d5e5ada887aa89c4d58567af39d5a3e07 | no |
| core | 26 | 9cfc252394eb21d05f45818dac9c374e2d141a35 | 591b909a4d216ed76d3c775484df52b54e89dc74 | no |
| core | 27 | 7f0a8b38aee771828fe7b3c7e54850249016d753 | 9cfc252394eb21d05f45818dac9c374e2d141a35 | no |
| core | 28 | 10088dfa1dd7ab0075f97e380121dff4f6a5222c | 7f0a8b38aee771828fe7b3c7e54850249016d753 | yes |
| core | 29 | ccace40e5a14ec51ae8ace8c65d27ac6bada4fac | 10088dfa1dd7ab0075f97e380121dff4f6a5222c | no |
| core | 30 | db82123108dec69ffc8541c815ae57a46ae45727 | ccace40e5a14ec51ae8ace8c65d27ac6bada4fac | yes |
| core | 31 | a31673c90b56ba72b50d037ff60829070d32e85c | 52ae7d1b6d2ed738904677a80edc0e61ef85fac2 | no |
| core | 32 | bf3e277c9819b45ae34810ff5aafd794fd7ff4b9 | 54597f22fafb1744718b98f3018da595374f8e7e | no |
| core | 33 | 211e70d4e1f1f7d99e06b378993f26e8cbd8937a | bf3e277c9819b45ae34810ff5aafd794fd7ff4b9 | no |
| core | 34 | 617acedd387ff80769c6b40c7b673d2c489fc346 | 211e70d4e1f1f7d99e06b378993f26e8cbd8937a | no |
| core | 35 | 96e8b8552314e177165496a6fac0ebb17117507c | db7ba1d30c0fb9e9e6eb2e39403a062fd93a973d | no |
| core | 36 | b6f5fd5cd0fff5432cd74774d5385cb657180959 | 27a5be132650dec2039193a4f5ee5c86cc001fd0 | yes |
| core | 37 | 5bcf191e60ff0273aa39b8170e9c4806c67becf1 | 58c07cc26439ebc1042083e6eaf3525c52d4f08a | yes |
| core | 38 | c9975c1fe180b2662f98d458c7ad249d08621710 | 5bcf191e60ff0273aa39b8170e9c4806c67becf1 | no |
| core | 39 | 9c033b7ce9f9d9e0bc4b12cf458cfce8c15f5a9f | c9975c1fe180b2662f98d458c7ad249d08621710 | yes |
| core | 40 | 34ab85e66496567a41bd10f24e74f22af3770fe0 | 2f84ab77f2bb958aed29dbfbe0a7c7d8e3a34039 | no |
| core | 41 | d621bdfbfef1245fb7a088c56edb9ed8f6a0906e | 34ab85e66496567a41bd10f24e74f22af3770fe0 | no |
| core | 42 | 488c9cf3d3ba40084f4073c23a53c11c94addab4 | fc2922a30054e600070950d312d644cfe2081479 | no |
| core | 43 | 85be50ac71f58ca98887c5ed8754e7411e978617 | 753fa3b3168878c497777488481a88c9efa637a2 | no |
| core | 44 | a913ba372a87ab6a61c16f35b7159aeb0f97160d | 463eea2bd0dabe48ec7f004ff96d78f3178183a5 | no |
| core | 45 | 39f1df59975f57ba011f13a181c1ca801f3296a8 | 22ccd8a087903e4d04547fc33bf2d0b43d998520 | yes |
| core | 46 | a4f74d1d2bea4484f026c9adacae6ac961fd0f82 | 5eca46a4bc5adebfb724a1c8e0e42852232152ef | yes |
| core | 47 | 86ea1d472275d353105cb2a8b2109c9ffc1a343e | e0cdd3878612560d05d75f042f6c7e0a9c0a55b3 | no |
| core | 48 | 1717ab02f720286aea8e4634a1047e6a6f2a1d45 | f0645c6ddfd69008cb51e1472b160c5e50dac06d | no |
| core | 49 | 57e7bba38f04a1c3d25094aa3b8a1ecad1ff429a | 1717ab02f720286aea8e4634a1047e6a6f2a1d45 | no |
| extension | 53 | f2927a164746a1a2da3e14680948bfbdddfd626b | f1af2168524a11476772a1bac64fa40b51c62cc2 | yes |
| extension | 55 | d4cb8b464bf1cbe69a8921fc8c9315e04a5f49cb | d473dc565f3aa451557247a81be93fbf260ac2c3 | yes |
| extension | 59 | 648a34ce8196ecf02504c0daed594bd1cd540210 | 4e9556cc24f773f8843f2e02f1c822c3b0ed0591 | yes |
| extension | 64 | d8605ef4c2c054610d2f4fbf1c00d182afa617e4 | 3c1012dcc2995d184ea24fe70e8ccd6580592aff | yes |
| extension | 66 | 911954347e4ad55ba4f5cf6b576095299e3b76a5 | 6eaa9e31993d1b35a7252246aab31837a365ae56 | yes |

## Ineligible candidates (replaced by the next one)

| rank | commit | why |
|---|---|---|

Run past the stop point and not in the set: 2 candidates (ranks 67, 68).

## B1c pair list: loguru (frozen)

Walk from 27821402e1e228b096dd8b4d05ce5d116d19e93b; history rule; stop: 15 breaking pairs reached at rank 93; candidates examined 94; core 50 pairs; extension 7 breaking pairs; breaking pairs in all 15; ineligible (replaced) 0.

| part | rank | parent | commit | breaking in S |
|---|---|---|---|---|
| core | 0 | a48a0e24f3f64f89031a9d2f508994f11bb6c55e | db0c8480b45ab8d79f7ff3eb554e91f8a4d08abf | yes |
| core | 1 | 14da892dceeaf3d5cc55b43de5e65c61bb795c4b | a48a0e24f3f64f89031a9d2f508994f11bb6c55e | no |
| core | 2 | a42fb8e4b44301376e61136a85a6df191f15aba0 | 14da892dceeaf3d5cc55b43de5e65c61bb795c4b | no |
| core | 3 | 086126fd8d0065336e40f7ea05546c5e62313e1b | e1f48c91cf2646b6429020f784881cd200663114 | no |
| core | 4 | 14fa062bdb4388d77250b1f7224024fea3c84bbf | 086126fd8d0065336e40f7ea05546c5e62313e1b | yes |
| core | 5 | 37a2db2d416141480abd68eb800a61c9c96b8a10 | b28978eb4fa1683073bbd54635429a60058fcec3 | no |
| core | 6 | f1e94ab838df3f6cf84ccc72fad6bfbc4ae0d99c | 37a2db2d416141480abd68eb800a61c9c96b8a10 | no |
| core | 7 | 22bccb728a83655594a9aba8b2c7e5145d28efe3 | f1e94ab838df3f6cf84ccc72fad6bfbc4ae0d99c | no |
| core | 8 | db6c40bac14fa090ac0a85a9b9707b649ece6a03 | 22bccb728a83655594a9aba8b2c7e5145d28efe3 | no |
| core | 9 | 91351df436a14279fc226b70b126fb869152fc1b | 0f9cdebfe84250e8fd73993a1ca0023ddc933de8 | no |
| core | 10 | a91c1cc9747cffa0e925689459fb9344c6b62b99 | 9da27db36edf8f59cbe8a6748f654e6b7c396acd | no |
| core | 11 | 5c7bc8bc9181a06860a4080bf2efaf7868b7f83e | c5f2ac161a027df85445ec4f317842c5f33007ed | no |
| core | 12 | 80bcf4e25da9f79617ef23ca0fb29b100caac8f2 | 5c7bc8bc9181a06860a4080bf2efaf7868b7f83e | no |
| core | 13 | 2c585a1c186b4dadd05faa4c21363c9479e151b4 | 8c2044efdf0eae08745b6591a0be7cb80e9a51ff | no |
| core | 14 | f3392829926b335283b0039bb63f785bb1cf214d | 901dc3368a7604167ab589eee7db3005df7b18f0 | no |
| core | 15 | 2718257fe1a393184e0e6e9222d93efa2193a95e | 565a6f63bbbc39da8cca365fcf7ddf757f79b5e4 | no |
| core | 16 | 4c8ebe267b82c4e97e2a2e7821b571199218e44d | 2718257fe1a393184e0e6e9222d93efa2193a95e | yes |
| core | 17 | de646c6ba64b1be484b6a77acb2e3a3dffaba35d | 4c8ebe267b82c4e97e2a2e7821b571199218e44d | no |
| core | 18 | 2465fca6ca2e52b59845371d3d230367d5b45725 | de646c6ba64b1be484b6a77acb2e3a3dffaba35d | no |
| core | 19 | e49dfa53cffc1116e25d58d727ff4eea34fafb64 | 2465fca6ca2e52b59845371d3d230367d5b45725 | no |
| core | 20 | c9f79295ce8cdbbe2805e51ae7de0bca9f1ed66d | e49dfa53cffc1116e25d58d727ff4eea34fafb64 | no |
| core | 21 | d37531b3d2cf38d6edba1d9645aea5eef7d6adbb | 3941b788d3c4c88933d910d576ae2754887430bc | no |
| core | 22 | 857f7a51edf8842aed9a4bf91c7a99a8405ebfca | d37531b3d2cf38d6edba1d9645aea5eef7d6adbb | no |
| core | 23 | 493fb2d5be52da5749c2cad5ed443ef54b57db57 | 4f5af16a2a26ff75642ceabc42033c649ebf5447 | no |
| core | 24 | 2a35b87a71d2dee1fbd7729e7dc40ebe3818fc5f | c102e0a22b52d6c7be5e619f4d7025f0861f51df | no |
| core | 25 | 5afeed841df9775e9bda903c191d8c870c013728 | 2a35b87a71d2dee1fbd7729e7dc40ebe3818fc5f | no |
| core | 26 | b71a9371c2fac9069092aa908f97815b00f90357 | 28749e78347ff013c36d6c74d85a2351062912af | yes |
| core | 27 | 9fc929a54ae6ef92208c90ebafd449b8f9e3e34a | 9faba68401e7fea32e0233ec734ae6d3139d4979 | yes |
| core | 28 | a4a6264d4b7ac4822a49244f72f8ee8995497dba | 9fc929a54ae6ef92208c90ebafd449b8f9e3e34a | no |
| core | 29 | d51903c3e8b92753a87e7085f630540a7b025586 | 5ad4f9690fa855638543cdadf2a3b45c3b45074f | no |
| core | 30 | e0ca15b306ae86e1c64f5feff76dca2b4f165eed | d51903c3e8b92753a87e7085f630540a7b025586 | no |
| core | 31 | b9acbad0f6cf53354af223c3afa811b912d9e0e7 | e0ca15b306ae86e1c64f5feff76dca2b4f165eed | yes |
| core | 32 | c926fd069dc9eadb04e48ca9692387b5e7372677 | b9acbad0f6cf53354af223c3afa811b912d9e0e7 | no |
| core | 33 | 07f94f3c8373733119f85aa8b9ca05ace3325a4b | 43907be3138a54f6f1d03560fa0fd9a73faf3a97 | no |
| core | 34 | a08cd5161d1f25c9f511faa5761f4ae51013cd88 | 20eb57f8728c64b95aa5fb1c5b34eedf1fb03024 | no |
| core | 35 | fa1c6ad67d0ce53a9f4cb702166535a261586dea | c1fb898827c9b6221e39c83f405caa28aa3956ac | no |
| core | 36 | 253e967d452924dba1ab739cf229406a582b2b67 | a37d2d12211cfacd2b10d5120ddb2d8d4efea9f6 | no |
| core | 37 | 117df9cb6a6f7fc4fe673d9d252d645ce33b69cd | 253e967d452924dba1ab739cf229406a582b2b67 | no |
| core | 38 | e43303fd8de045b4fe6ee83a724391206eee9979 | 00bfb098d5209bb9af7eb227ed31c4b311feea91 | no |
| core | 39 | a0b97216eee9dd044f9b4cec733a2c8c52ef4c54 | ea483a4fea7d10b4108d39aff7c7a55ebd75801e | no |
| core | 40 | 0c3dc1fb017a205a2cbc24e72fec5c811f4a318d | c356602d2642c3ddd6d5d29551b8fb4de54a021b | no |
| core | 41 | 8371e7d1fbd0d12b58457c08f50a4cfc96347aed | 0c3dc1fb017a205a2cbc24e72fec5c811f4a318d | no |
| core | 42 | ae3ed2cd54f3908bcf49d2b52253c07eae11e3b5 | 7ef57c3e6d8ad7dc2bcebf6d32465d306d3f0acb | no |
| core | 43 | e040edee7c3c645fdf6f3f775d4ff0e8b4fd721b | 9a13a38cf084ff97f6ef5b43ec2e82f42b7b8f54 | no |
| core | 44 | c12dea1a7a30c2874082a04c80c256da32c2093e | d3c0abe9422e9f0ddea2df5766336f801bd36a92 | no |
| core | 45 | 4c9b7e08867604e2203744f424f641755c170b99 | 21cc3a5f4beff25a25ecf74cf6c15bae767fd86e | yes |
| core | 46 | 1d9d58c763fdc747eaf0689f53f5270eea32f3f4 | 4c9b7e08867604e2203744f424f641755c170b99 | no |
| core | 47 | 0f0b698f91cfd9aadff10aa750bfc8abb4b6a18a | 1d9d58c763fdc747eaf0689f53f5270eea32f3f4 | no |
| core | 48 | 2e36263c91921e3a0b6309d1f26a5fbc019f4502 | 0f0b698f91cfd9aadff10aa750bfc8abb4b6a18a | yes |
| core | 49 | bd59ca4a8d47f2e7c026310a6525fb3f073248ba | 0e54edffdff09b5fb87edbca301ec6407bf868c0 | no |
| extension | 51 | a1989d350f663eba629a38e5471162ac8c827d70 | 9c9d137b12cadf2e7fe3f33bd9cabb7c0779aad5 | yes |
| extension | 60 | ca6dcd0c3b3f67d882f208e6ec42bfe3113c3bad | d38ced7539b888e9e9db7495f49f4499b3ee77e1 | yes |
| extension | 61 | f2d5133165ffec84a9e3c5da3c4186acc5966771 | 4b0070a4f30cbf6d5e12e6274b242b62ea11c81b | yes |
| extension | 85 | aee1068c2e10330d24789b622c47e4e99c2131cd | 0940f9233529fc0044d3963320a5741a016412b1 | yes |
| extension | 87 | 981edf0a1c6ae9782a89aff825265c3732fbd058 | 7a2340452ff1affad00e507343da82e72146c9f0 | yes |
| extension | 88 | 8c425111390f7c2e8cec3185d18ac9ab111dc0b0 | 981edf0a1c6ae9782a89aff825265c3732fbd058 | yes |
| extension | 93 | aced68d4354f9f16998328ceb98683be2d216ec3 | 1d11396329215ecb8c71d5e8d9b54171badf201c | yes |

## Ineligible candidates (replaced by the next one)

| rank | commit | why |
|---|---|---|

Run past the stop point and not in the set: 4 candidates (ranks 94, 95, 96, 97).

## B1c pair list: pvlib (frozen)

Walk from 72ced3c8f2d349ab4f32279da9393f266d4af180; history rule; stop: 200 candidates examined (rank 199); candidates examined 200; core 50 pairs; extension 5 breaking pairs; breaking pairs in all 12; ineligible (replaced) 112.

| part | rank | parent | commit | breaking in S |
|---|---|---|---|---|
| core | 0 | afc90f67ddb66508c43cfe474acfaa3ab427eb0a | 72ced3c8f2d349ab4f32279da9393f266d4af180 | yes |
| core | 1 | 1eafae0edb78a16b0ed8e531c85ca70498a76a20 | afc90f67ddb66508c43cfe474acfaa3ab427eb0a | yes |
| core | 2 | 171f10ca1c2a73ea41a06e4c6ecf4de1f53523e7 | 5c86e8c100b520540a8e43e0fb0c947559d025ec | yes |
| core | 3 | 22364d85b2f0844624b9a8160ea38535b82d8360 | 171f10ca1c2a73ea41a06e4c6ecf4de1f53523e7 | no |
| core | 4 | 6caa903b7bdb6db5b1c83523edbbfc2c8204002a | 22364d85b2f0844624b9a8160ea38535b82d8360 | no |
| core | 5 | 0507a3bdf0e4fa53cd777b73dca0ee37ad0565f4 | 6caa903b7bdb6db5b1c83523edbbfc2c8204002a | no |
| core | 6 | 2ca40aa377d0871905f3c12f7ab0de0d437e2e21 | 1a2a2bef15773413e0eb3ad752e54fe802d5f5e2 | no |
| core | 7 | 6440adac8ee8af28c7b5bf083f9398b01bfa97c1 | 2ca40aa377d0871905f3c12f7ab0de0d437e2e21 | yes |
| core | 8 | 0604d9b5b2e9b803568de42f201d24fd13760d74 | 446260940dd88214eb0ebba6116703a4410d7bf7 | no |
| core | 9 | cb37129475ec7b80224d701302257a0cc4acc77a | b50b56f6cc30f11c39935c736854f22d5810c44a | no |
| core | 10 | c12a477d52494afd685088d54b01e7b0343019f6 | cb37129475ec7b80224d701302257a0cc4acc77a | no |
| core | 11 | 042af42d55881eb680126cfa7578714cba6e8598 | c12a477d52494afd685088d54b01e7b0343019f6 | no |
| core | 12 | 2eaea2c3bcdc6a81bfc21389f5b3a4906c14d193 | 042af42d55881eb680126cfa7578714cba6e8598 | no |
| core | 13 | f61eec6c3f7bcf7eb6abc212dbc0a4c1a5d77fbe | 2eaea2c3bcdc6a81bfc21389f5b3a4906c14d193 | no |
| core | 14 | 6af80da35a7c96059c534ee38be9123bcfc7f50f | f8f60f482a2f534d39fa2715e20fdb54f5651fe9 | no |
| core | 15 | 6d886dc0fa8e0fa1d011e9332f609cee526c9bbd | 6af80da35a7c96059c534ee38be9123bcfc7f50f | no |
| core | 16 | a17da47db22dff9c17c0d937a0202279a716af8f | 6d886dc0fa8e0fa1d011e9332f609cee526c9bbd | no |
| core | 17 | 9c87e5e8d3d2a5d98d65ebec0dc66e7d8a8713ee | a17da47db22dff9c17c0d937a0202279a716af8f | no |
| core | 18 | cbd72f5125d30f22c848ab3fd547726b7f9a8f9f | 9c87e5e8d3d2a5d98d65ebec0dc66e7d8a8713ee | no |
| core | 19 | d6379ef681f99c54cfea698728d71493ae25f1d7 | f5002c7e7d94b8b11b1f5598afbffc1a3fc44e39 | no |
| core | 20 | 7abccdaada618a374091d9ab6ab4aaecdb3a6b5b | d6379ef681f99c54cfea698728d71493ae25f1d7 | yes |
| core | 21 | a05e0c49457a34f1b71e68163013787b69722146 | 00aabaa2ec32e4d204eebd13de1f63a7078283e2 | no |
| core | 22 | 5df830e4f8ee9030da1f86395e768e25dabeec4b | 633ea87e235980d77d916baf6ca71f4784d291a0 | no |
| core | 23 | 891778cc9ceb11e159991d08a6d6cb2d09661bdf | 5df830e4f8ee9030da1f86395e768e25dabeec4b | no |
| core | 24 | afdcdd4acc3fd00420a656b1c106d9a8bb85ad29 | 891778cc9ceb11e159991d08a6d6cb2d09661bdf | no |
| core | 25 | a6995c377d65ce850c2d744ad42a2a79f6d511b3 | afdcdd4acc3fd00420a656b1c106d9a8bb85ad29 | no |
| core | 26 | 0781787b7efa381ce26d226dd35dddf6a2791502 | a6995c377d65ce850c2d744ad42a2a79f6d511b3 | no |
| core | 27 | e77714ccff60fcee314b9d9c6e6fae0ecfcc6a42 | 0781787b7efa381ce26d226dd35dddf6a2791502 | no |
| core | 28 | 38eb89e5a9ac3b61ca71834a3e92af7dd51e03f5 | 943fcbe95230f14e79248a4f046d0a6cbcba6185 | no |
| core | 29 | d9acdba33cef3895975b8ccc6be7128b1a43eb22 | b6ac5a18b5fcbd6e17b771ae2a67d47dc9c548f5 | no |
| core | 30 | 36d6f74a8da461966cb39a01fa0c45d5d0258e97 | d9acdba33cef3895975b8ccc6be7128b1a43eb22 | no |
| core | 31 | 29b1f86e515bdf6b0b2bf9fc0addafb10646f572 | 876700419156c6fcc7c754270c013d1f2d3ba909 | no |
| core | 32 | 4cfda4a14366217ba9bb3b15d2531c61b7507e69 | 29b1f86e515bdf6b0b2bf9fc0addafb10646f572 | no |
| core | 33 | 0f324abe45db44b58ea04068738fbace33bb37bf | 4cfda4a14366217ba9bb3b15d2531c61b7507e69 | no |
| core | 34 | 94c3fc5912bdc9f67655f5b71d17211ee2c85384 | 5803ce3ccd9ac80d494e10354dac13ac069e8557 | no |
| core | 35 | f4fa92e43e0ddbd8f4552e1d1d89d7d4ba0ec267 | 94c3fc5912bdc9f67655f5b71d17211ee2c85384 | no |
| core | 36 | d45790a0ab79c29b82466bd5d41bc9f78249a024 | ad89390044ce3acd09d69dacbfd35f0cc7d83e92 | no |
| core | 37 | 339e6aae28a11f39a2e18bbf110fc368e18b1e72 | d45790a0ab79c29b82466bd5d41bc9f78249a024 | yes |
| core | 38 | d8ea82b98dc20fa6bd4a9b871e3354c45ecc35a3 | e80355eba43d09dcb3cc3562af31b4c14ce0c5b3 | no |
| core | 39 | d6baf97967054cbb4d2ce0f74f65d6fa6e27c2c5 | d8ea82b98dc20fa6bd4a9b871e3354c45ecc35a3 | no |
| core | 40 | 5d23f145efbe5b4ab44ceda5d29e16eecba288ff | d6baf97967054cbb4d2ce0f74f65d6fa6e27c2c5 | yes |
| core | 41 | a14e95e07173fce14b9a2a7173eb6321bd78059b | 3837f549bd78f0682f2102e40204790d2717e25e | no |
| core | 42 | 524fa553f3b956a2cf89aeea32548e2a65252f67 | a14e95e07173fce14b9a2a7173eb6321bd78059b | no |
| core | 43 | 9dfcf45b1329e05084b3cfd7134f95c454ba88c4 | 524fa553f3b956a2cf89aeea32548e2a65252f67 | no |
| core | 44 | e59d2b816b2ca453ba1c882da346baeb74197d4e | 9dfcf45b1329e05084b3cfd7134f95c454ba88c4 | no |
| core | 45 | a2abe3e2d12d5a17411ca408f545b0bdfba1db15 | e59d2b816b2ca453ba1c882da346baeb74197d4e | no |
| core | 46 | aaf42f68d8e9cb23569295a9c359f606bf07a2e5 | a2abe3e2d12d5a17411ca408f545b0bdfba1db15 | no |
| core | 47 | a4c4c21b1865fd3c012b6349a5ad97f4011def99 | cbfa29237d9b303cb4c07caaa486403384aca6a7 | no |
| core | 48 | e2b1d9b39692bfd38d8e377a412efce84e38ec4f | a4c4c21b1865fd3c012b6349a5ad97f4011def99 | no |
| core | 49 | b5e89be2dc7ec761fd1bf6eb21691fc10590c95b | e2b1d9b39692bfd38d8e377a412efce84e38ec4f | no |
| extension | 56 | 0d09130cfc1554313327360101bfac8e65d4bf9d | 2e9c2c0b4f9c759f851f881d2810120793d31ea2 | yes |
| extension | 62 | c6547b5e8120f592254bc48ac8e37baf4bf0e85f | 4b1ba1d8be6a32a93f8813a5e61f13237b3d864e | yes |
| extension | 79 | d53f97e984bfdd268aa92f8bf482ced0edda0110 | 07d5c9f9ae285b83ff001ca3c6594eddc597bfc2 | yes |
| extension | 85 | 345b26ff9c839e682c4706d29b3da2d8970ae7c1 | ec6fd33ebd359278767e06de3f6a968c16bda588 | yes |
| extension | 87 | 8668a612f9bc07e1a510db0b1a50464bfe970f4c | ad2e6ac4ae1be27cea2ab946047dd0f42d445a8f | yes |

## Ineligible candidates (replaced by the next one)

| rank | commit | why |
|---|---|---|
| 88 | 8668a612f9bc07e1a510db0b1a50464bfe970f4c | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 89 | f7870478619848f0efc130512f67ccf7e2217c3f | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 90 | 92c0e5bcfca717056971c27c556ff443d07d4e4c | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 91 | 3c7b5dae782a00012b0855fef5519c52faefe400 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 92 | c4a2b4bdb99216dbf1bf1dd58c7156f25c0e7458 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 93 | e5fa03cc604413abd964e091fefc58ac14d63274 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 94 | 923e025dd32a05ad7c9beaa442d2b83a7be53731 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 95 | 33045d25a009c6c160ef60f42955dc4fb64286b7 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 96 | 74e1fd167a7e3760718ccc1e4c5b7025977dddb2 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 97 | 1e4d6f5fbe5a6165ddb85a271ea0d9d473be71cf | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 98 | e92ee94be24c2a74375d679f6bc420a5b3202bbd | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 99 | 26acf8ae894fb54ad9ef6836757ef4406d4bffae | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 100 | 8efe6c4ec1bc3ec24223ebc8d2b308ad6d7fbc1c | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 101 | 859a7cee393125741ab143e340dfe712ea0c2a5f | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 102 | ffb86bb944412fa9f4341b04e66fec26f1777b20 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 103 | 6bb149fa8c933ea32a060198864a12887dc5c538 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 104 | 477c923b5a2ca5ee1f4a38303afecc45275d4a7a | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 105 | ac70b147aaae212492e369b16dcf2a2c33522e78 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 106 | da4110f1ba6d2e35aca43a2efd9f3c7ab37c7c4e | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 107 | 8057393e6eaa57ca1ea60bc79205b94d00b33e42 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 108 | 12ba8ee00dbe1cae3d4b4b4d8c0098f9144156e3 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 109 | ae848177c7cafae78e4a28a7f9871c29ac484f92 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 110 | f430a745528d5d645024bb6b4b6d82ee350043ad | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 111 | c18a00413fde8021055f8709bbc67ed9789bf9f8 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 112 | 300aedc27f3a78ab9dc850880d1def92055bc079 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 113 | 6ff02e5295a2c57f7225a4be54a34cbcd10cca91 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 114 | 73cff15eae2336ffb0f402446f686c81f564bae2 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 115 | af8dde56f2b65a12ec42a78fb9bafd41a48738d3 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 116 | 46851d91bb70e9b5521feb7ec119b057ec3d7f70 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 117 | 6072e0982c3c0236f532ddfa48fbf461180d834e | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 118 | b4087417384d278bf3242feb15b05372781e0015 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 119 | fc8eebb4d374b309fe4779d9164aec9a1ba8850c | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 120 | ccfee19dc4b6f0d46c189ee8f15575ad99b6755d | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 121 | 7608eda81d8302d66be6a686f85f9c3eb5cbe955 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 122 | cb4c1355712255c27ec5211a3cd9d93f12518613 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 123 | 664f884351ca6b7e3ce4e112157782c5d67cf9d9 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 124 | eb7b34aa1131782e74119c91f7f1aadf3fdbe19f | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 125 | 4237a674d6c5f461e00e8c6f972c47f516dd28f9 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 126 | 5f7109b3e62b51d73f692f3798f943af014abe1a | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 127 | 27a3a07ebc84b11014d3753e4923902adf9a38c0 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 128 | d2fbfb247979282ba1fba6794dec451c0b1e8d57 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 129 | 29074f53f1af67577e4d429868417eba47b545ab | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 130 | f8b129418025b47ad669ba4802d03348a275e329 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 131 | 0c66e09fd9cce305783ef22fd2fffe7aeeed2dbc | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 132 | d084baa197915bb4b2adfd4aa3d27a90ae23d706 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 133 | 3e16ba999fe9c2e836db842129ba91c24502e5fe | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 134 | 5c20c8c908de97e0e342420528530f3f01352318 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 135 | 51910d1b838e2f8d0adccd2e1123c0602115a187 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 136 | e762e8a9b5594cb60d8a8571aae7a738cbaef0bb | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 137 | 996361d56dce8d4f14b0a1f3484528b90eb50ace | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 138 | 3aa2c4db5b704a5789b1f0a39870c5b14212bafb | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 139 | c0639926dab1de2926b35e62db3166736deb44a3 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 140 | 6bf9e079518793df1cc421d7e333962dddd34bad | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 141 | 4ac847fb53b26d47c84af214a67a11f29aac8543 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 142 | 9be4487def08560510b7a131e888ec7eeef92ad7 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 143 | 81e5593d35aae8637a313e2b9988f3a3bdb78035 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 144 | fa9dc9bb66557d08abed882a4a015809d16da219 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 145 | cfd6e78235e9eff55308f138d4dfe79317b72299 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 146 | cfd9fcc924686f0b9dbcc942c427568678deb2cd | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 147 | 0bc5a53dedd8aa9e553c732a31003ce020bc2f54 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 148 | 19467f3ffbf6386b42d7f44ad9637ee45cef24d6 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 149 | 964dc435ca117d47c74da47345ace976b70a471f | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 150 | 209376e288fe7c928fa2e0a1178ffa44612112f7 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 151 | 14041cce0d2dab9640202df7ea5113ec9c0da330 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 152 | 948d820ec7181b2ff375087f8a36388c555282b0 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 153 | bc0f0ff4e8580797af6672ff7c590caa1c78d6ed | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 154 | 6606af7775ac18ee1334ff3b1ad5589fef1f4e04 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 155 | 9d8ca5520dbf448a87ec2219d9b48a3dfb9f036f | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 156 | e643dc3f835c29b12b13d7375e33885dcb5d07c7 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 157 | 81598e4fa8a9bd8fadaa7544136579c44885b3d1 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 158 | 763dd0a7d0bc0f195315717bdf2a6d8b4c7169fc | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 159 | 100bc179a6672d82ec766fb1bab4c8e25e8231ad | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 160 | 0ec9181ccc17412f354203c8ed4b07922f538e1f | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 161 | 40e9e978c170bdde4eeee1547729417665dbc34c | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 162 | ebf29a4591cfd92835d43e47e6f5c70127036f2d | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 163 | 311781d2380997044da0e484dc90aa146a74ca44 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 164 | 5f6aef6d7867daa4ae08e5c28ea20f64995c775f | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 165 | 1c60a5de5f0e1326b1528e074fe8d2b3c4a720aa | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 166 | ad832cd20bc64e327e4354c47b8bbba1b960461d | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 167 | 5596be380227cc71ef67fa066683f1edd22606b0 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 168 | 75d800a37a2113350d628a44f78082ac41f90ef3 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 169 | 5119b4281fa9de8a4dc97002b5c10a6d73c25a4f | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 170 | 4101bb22cac036730ed6eb553d26a16fda0fb946 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 171 | 909f86dc67eddc88154c9e7bff73fd9d6bfe2e4d | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 172 | 26579bec7e65296223503b9e05da4af914af6777 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 173 | 50e199815b3833e6646eaebcd5afe02a0865a9ae | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 174 | 30c62e368529df01faa609d6b38456a7b0db9b53 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 175 | 247d2f1ba7ce95428608f2cfa833249f68ff604d | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 176 | 275e6718caf7486cb5b7dcf29acd59499ad51f7f | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 177 | 3def7e3375002ee3a5492b7bc609d3fb63a8edb1 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 178 | 4c24be0475a5fe4c736b0a401a174d295fe75945 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 179 | c1856ac5a7ed4e544ca4f6ae865a975c7b41538d | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 180 | ef8ad2fee9840a77d14b0dfd17fc489dd85c9b91 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 181 | f66cb913a5276177aed3d6caf84e41fb3206c741 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 182 | bbc863dc1d0889160d255c2d74bf24e2b98cf08d | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 183 | bee329bd926c308a3e07e9099999fa37634a2f88 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 184 | 7bb30ad6e9d599d10510c7b37d95d56f14e846b4 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 185 | f041355e825717b4bf2c22eb180c7a342cc59835 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 186 | 7e88d212c786d0ad334dce6fcafaf29339ff60ab | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 187 | faf27fee1fcbae3b7056bd02f9e98b7d6e5cb42d | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 188 | a19b528612fce724eba6faec9d4d1223e85dd462 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 189 | 55e05776877416fb2bcc43eeee4119b8b0504942 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 190 | f5fc123bab461cbbcf354a007d983785ca7cb12b | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 191 | a49123bd659e12b05b7a6fe68dbc14ffd624f1b1 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 192 | 5a7c541e43833253489b64a785335f8f16f04138 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 193 | f82fd685ee74b53381a87c08042f5165ff5f2c2e | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 194 | 771eb46c8bffca2cd07529dbd5bf53779613d6f5 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 195 | a5f3ef43eb0f9e4b60d40b6b8cc546a2014d5536 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 196 | e6e5b043f5f59af1c5fde0f25cc1793d79caa78b | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 197 | 4bdbfd64468091b0ed23d596ae316c451c9b7436 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 198 | e8da6a5bb699d07219aa847eda9e73ef1cc8d856 | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |
| 199 | 8e0b724f2514e53b60b3edba2db7c66be87867dd | does not build here: the plain run at the parent gave no outcomes, twice (exit 4) |

## B1c pair list: pygments (frozen)

Walk from 0200c3c0e35b1590bb917710fe90ae0000db3f82; history rule; stop: 15 breaking pairs reached at rank 117; candidates examined 118; core 50 pairs; extension 7 breaking pairs; breaking pairs in all 15; ineligible (replaced) 0.

| part | rank | parent | commit | breaking in S |
|---|---|---|---|---|
| core | 0 | 16b39780f6bab271f754a22265ab8b306dc9ebaf | 0200c3c0e35b1590bb917710fe90ae0000db3f82 | no |
| core | 1 | e5e4cf7b61141a2eb9ce321360beaf279a07f223 | 16b39780f6bab271f754a22265ab8b306dc9ebaf | no |
| core | 2 | 27afd50c783af7ebe7bd7e3119699cceb075b545 | e5e4cf7b61141a2eb9ce321360beaf279a07f223 | yes |
| core | 3 | 0d558fb180ad9c161ca64b3ca1246c58fd5d0062 | 27afd50c783af7ebe7bd7e3119699cceb075b545 | no |
| core | 4 | f6fcef86df5d68c9cc9dca665b29cd015e0ddcdf | 0d558fb180ad9c161ca64b3ca1246c58fd5d0062 | no |
| core | 5 | 1e376e81debe92d2468e69578d8b92619867b483 | f6fcef86df5d68c9cc9dca665b29cd015e0ddcdf | no |
| core | 6 | 3b4be4abd4a8378eec0c79aacca1bb3629e9c402 | 1e376e81debe92d2468e69578d8b92619867b483 | no |
| core | 7 | b073d8adf1d6073d63b896c8520a9db5a19e99ea | 3b4be4abd4a8378eec0c79aacca1bb3629e9c402 | no |
| core | 8 | 510a9c227e2d99b52d344862514b935da1b3cb3f | b073d8adf1d6073d63b896c8520a9db5a19e99ea | yes |
| core | 9 | 76c405cdbe2ee03b7ef4b396ee49c34837dbba1d | 510a9c227e2d99b52d344862514b935da1b3cb3f | no |
| core | 10 | 797c4c4481da07f3f3fca253ea4e2959e98b7059 | 76c405cdbe2ee03b7ef4b396ee49c34837dbba1d | no |
| core | 11 | 2a131b1adf32fca48b76ac959850fbbecf787887 | 797c4c4481da07f3f3fca253ea4e2959e98b7059 | no |
| core | 12 | 94702fe584fefd899fb1ae473381c716af470640 | 2a131b1adf32fca48b76ac959850fbbecf787887 | yes |
| core | 13 | 147c5b3b7e61111a88888c4b88a7343ff1ba1418 | 94702fe584fefd899fb1ae473381c716af470640 | yes |
| core | 14 | 04beeedecfd16a21468a74d2b98d3138cb90c1ac | 147c5b3b7e61111a88888c4b88a7343ff1ba1418 | no |
| core | 15 | 59b6d822fa0fd9646102147342d1b3eaf5c6036c | 04beeedecfd16a21468a74d2b98d3138cb90c1ac | yes |
| core | 16 | fdae4f7637347412bf8c906b09a2275a23f40a78 | 59b6d822fa0fd9646102147342d1b3eaf5c6036c | no |
| core | 17 | 076a676155ad62beccf582b29ab1af03d28c717f | fdae4f7637347412bf8c906b09a2275a23f40a78 | no |
| core | 18 | 74fdf56ecaadac6a196a9c0a73a0c63851fa6215 | a1fd09bc1f538c58802a4cf77bc07e950ef2891c | no |
| core | 19 | bccbab60da3962553390d4015c351a01d065720c | 74fdf56ecaadac6a196a9c0a73a0c63851fa6215 | no |
| core | 20 | 78fee6a6def8c82b580b47c2e3e59062609515e4 | bccbab60da3962553390d4015c351a01d065720c | no |
| core | 21 | 20d83b25577225a92833ac1d6d2dc9d4a220cc06 | 78fee6a6def8c82b580b47c2e3e59062609515e4 | no |
| core | 22 | 6fe2c3140bf6bdd52a3474ac955df0e0799433a4 | 20d83b25577225a92833ac1d6d2dc9d4a220cc06 | no |
| core | 23 | 98aa256034403c29cf49d8ec5d190002e0fc1c85 | 6fe2c3140bf6bdd52a3474ac955df0e0799433a4 | no |
| core | 24 | bfb35e6959e50b50c0e1e085239db225fa7f1178 | 98aa256034403c29cf49d8ec5d190002e0fc1c85 | no |
| core | 25 | 10d46aa21a5cd60e23e9556453d4daef747f2ceb | bfb35e6959e50b50c0e1e085239db225fa7f1178 | no |
| core | 26 | 8b754daf4dd2e074a96477baeb15fa068386effb | 10d46aa21a5cd60e23e9556453d4daef747f2ceb | no |
| core | 27 | 2187447879805b825d394963dd569eee79f4eaf7 | 8b754daf4dd2e074a96477baeb15fa068386effb | no |
| core | 28 | 787cf6e4c24a20a58227f3afe8d6c7f106c2e53e | 5a2ab6f294c8ca79ff941c68e3b8fbb072228f20 | no |
| core | 29 | f49fc015933525140d4e1664291b31a8b3295191 | c3e70868f247e9b8aa48f45d090d706e36ed96a8 | no |
| core | 30 | d5c435d694290092fd72087ff3f7a86efb536699 | f49fc015933525140d4e1664291b31a8b3295191 | no |
| core | 31 | f5ef47a7e12b8782602dbe5f086c82f6bfcfa077 | d5c435d694290092fd72087ff3f7a86efb536699 | no |
| core | 32 | 9c2d497dcadc586e4b9af5c191c2176181c69382 | f5ef47a7e12b8782602dbe5f086c82f6bfcfa077 | no |
| core | 33 | 9703ead209a5f828f71a0ff021626be1d6547ce7 | 9c2d497dcadc586e4b9af5c191c2176181c69382 | yes |
| core | 34 | faa020992e704e241486f4894754a7b0b2e64e8b | 9703ead209a5f828f71a0ff021626be1d6547ce7 | no |
| core | 35 | 08902846770eda9f4be7f25a51121ed3eb3f3f23 | faa020992e704e241486f4894754a7b0b2e64e8b | no |
| core | 36 | be6bfb1ff9674542d6164281d9292809ecf3a9a3 | 08902846770eda9f4be7f25a51121ed3eb3f3f23 | no |
| core | 37 | fdceaeb0db07a81918e0018604b1df5e6e6359df | be6bfb1ff9674542d6164281d9292809ecf3a9a3 | no |
| core | 38 | aedd0fae0848f524f1a7029ebe2c0a4a8f04abaf | fdceaeb0db07a81918e0018604b1df5e6e6359df | no |
| core | 39 | 661463ea05b460ab99de2b0059457574f7251631 | aedd0fae0848f524f1a7029ebe2c0a4a8f04abaf | no |
| core | 40 | b4121f9f42035ede552ebe6df11e18b8c42715fa | 3b885ddf6bae89cad34f17408b3ddfa71adbc070 | no |
| core | 41 | 2005b41434a8ac1889d5a95ebed591e8a48665c0 | b4121f9f42035ede552ebe6df11e18b8c42715fa | no |
| core | 42 | c001c2521f0d1b8fc8db2f2150c3a0a195e36e92 | 9ac37c9797ab75e6efed20f8b9406751175ea7df | no |
| core | 43 | a763de564943ea67ae5914dd615e9e50830e83d1 | c001c2521f0d1b8fc8db2f2150c3a0a195e36e92 | no |
| core | 44 | e14392faa7c8ce97b28537bce84be2f014c98f85 | 7d7ab7fa3d56707e8820a50fbd365597779b7a8d | no |
| core | 45 | 1d4538ae8621d766ecc91ff59caf76ab75983abc | 708197d82827ba2d5ca78bcbb653c7102ce86dcd | no |
| core | 46 | 2ceaee4e634eebae2d10a47fd05406871f6bac8f | 1d4538ae8621d766ecc91ff59caf76ab75983abc | no |
| core | 47 | d7c3453e342dac319f58e4091f4ef183cc49d802 | e3a3c54b58c7f80bc4db887e471d4f91c77844ed | yes |
| core | 48 | 9f981b2ba42b88ca5bdcebf12cd01efd7cd80aec | d7c3453e342dac319f58e4091f4ef183cc49d802 | no |
| core | 49 | 4f06bcf8a5ba3f2b5bda24a26ccf041a1a65d91e | c3d93adb9827fc054c3c12b47bde31c781a36a93 | yes |
| extension | 55 | 690dd202b33c6b7ff7efaea12df9752f3f6a0378 | 8e4ff26ad9cda874dee6e4f7033d59402fc19fb0 | yes |
| extension | 67 | ab32ec27604257c5aa48b7484bec1e9bccc9a4d5 | bdd74ebf8e7accc93f149cae6f90fd4acd4560d9 | yes |
| extension | 75 | 9b50756aa0891ba73a708e0dc2e5fadf1bd06b31 | 0c1efaf68410a31f1bc1c11b90299b32272e9e04 | yes |
| extension | 89 | b03c2ac29da8e03b8463902734dbeb185d8b0876 | 96fff34d1196f95e556ba41a6eb90f358bd9916f | yes |
| extension | 112 | 5822fd1fda4ded57651b6e95664da2c37bd0ed58 | a9858663ed85219ed7475f5877b22b9cb49f660f | yes |
| extension | 113 | 43bf86fb86f0a3a4bacedc65eace650947ecee51 | 5822fd1fda4ded57651b6e95664da2c37bd0ed58 | yes |
| extension | 117 | a522163c58feb0d15d44dddc123dcdd495bea572 | ed139881e3f4e39cd4db076c87e4b118d91ac705 | yes |

## Ineligible candidates (replaced by the next one)

| rank | commit | why |
|---|---|---|

Run past the stop point and not in the set: 3 candidates (ranks 118, 119, 120).

## B1c pair list: pylint (frozen)

Walk from 3b7729105e6566587a67204d9f36789f468c87ed; history rule; stop: 15 breaking pairs reached at rank 52; candidates examined 53; core 50 pairs; extension 2 breaking pairs; breaking pairs in all 15; ineligible (replaced) 0.

| part | rank | parent | commit | breaking in S |
|---|---|---|---|---|
| core | 0 | abb81878fd114f309297b35e1d392bee0d196fbf | 7b28cf474796ecfb875c3c812e30865222623e41 | no |
| core | 1 | 44bb14ef8c846a61a333e2a86224add0b5ecfe3f | abb81878fd114f309297b35e1d392bee0d196fbf | no |
| core | 2 | e22a2e789e9d7da017be57a178336cd6c8f318bd | 539ae45e7fe7775acb10c472fe2e7ee9b62ffb4f | no |
| core | 3 | bc1669b2f7ab42015426a49c1692851bf0897d24 | 007a745c8619c2cbf59f829a8f09fc6afa6eb0f1 | no |
| core | 4 | 3f99fe70fa35cf0d5821e2c2f7e8b02d8925cce2 | 5c6950ce6fb156bf5e0f5a373695bb586d64d154 | yes |
| core | 5 | 02ed8cb07e2de585af03ee52400815caca89294a | 3f99fe70fa35cf0d5821e2c2f7e8b02d8925cce2 | no |
| core | 6 | cf13bafe41ccdde8c7c04fed1059ed5fb36929b0 | a4754855e02e8651c4805a23c0f742b788943d19 | no |
| core | 7 | bce5f0ced08353594bd8df7fd5a24535e6f82f4f | d32afef289f74cf88c487304924e8b080ec64485 | no |
| core | 8 | 47579c8b1eb5bac16d48a9ce0ba316944256a62b | acf7705968da21b0396a6532cd8e8b0f1f8cc806 | yes |
| core | 9 | 8138620456cc1af795747e9ede650c9c9888ea50 | 47579c8b1eb5bac16d48a9ce0ba316944256a62b | no |
| core | 10 | b2598faec18d147a491ff4ec1e9d0fd138e0342e | 8138620456cc1af795747e9ede650c9c9888ea50 | no |
| core | 11 | 05e83c49d8b3f31d7b0868aee005be23c0ef3e92 | 2eba0bdafe0c2b642545338606a5381b87e66405 | no |
| core | 12 | 9822fe9e5662f4d5507213010f74958a91a7012c | 05e83c49d8b3f31d7b0868aee005be23c0ef3e92 | no |
| core | 13 | 80f29468e5fd9d14e3c7f5a198aa60706fb6b9c3 | 649c8757c7b04af559456597056967f776833946 | yes |
| core | 14 | 14b242f66d3c8f0e3f27b05f948ae9005052e8c0 | d94194bef40aa634e422c81a1c01f9e9ef325237 | yes |
| core | 15 | 22254bd33512edc88765420895b4a830afc605ac | 6456374d239cca989c6601ea894bd0222036d111 | no |
| core | 16 | c21276fbf53ac04e2a5d22363524cecd44ab38cf | 0d5439be42e3ec94ecfbbb2cb49220e04d656113 | no |
| core | 17 | cb125773cfd83005455ed55d0710e375720b1ff9 | be1968e6aa59c8de19a778c280b192e53471a96f | yes |
| core | 18 | 55098c79725935e29fe7e5e5841b0e364f0ccf3a | a4e91d7f116fc46307e0aa007ad965980cfa9a4d | yes |
| core | 19 | a9856221d1ede929a423c0c92ac46d9888700ee7 | 55098c79725935e29fe7e5e5841b0e364f0ccf3a | no |
| core | 20 | d0b0dd2f166ebb7ae63accbb66a88c93e7217eb2 | a9856221d1ede929a423c0c92ac46d9888700ee7 | no |
| core | 21 | 68cb5b320653ad64c68ff48a4bb4ba449a01d3a6 | 3e9e613bf5e84c9078466c8650209079a4e8ce4b | no |
| core | 22 | 0687c851e14cf187bb213128c4f23feecd0105ac | a18a27f8ca83545c548fb8e6eba2ab9f99401fe3 | no |
| core | 23 | 5c59b48acb5e0c8ec92e656f820b53cd41915f8d | 527505ed58403ebefe6a5cbed00e81249cef6e7d | no |
| core | 24 | f04761b3ed5ec6b1abdc3b86dac9f79d15ae86a2 | 5c59b48acb5e0c8ec92e656f820b53cd41915f8d | yes |
| core | 25 | 4e4f04f5ecad4acbb8ee6e063b393b8dca96c667 | ac2ae537468466f390432676e0dcea519ffa5277 | no |
| core | 26 | da0d3fca30936d8627d3f4ded35e3d683fbdac84 | 15a5ac03c45f6888a5a3b6acc72a72da27495567 | yes |
| core | 27 | afa830d8f66daff98b85aa2bcda76e63d97a73c9 | be530855265e6548ce1e5db54b2e3dd95448f45a | no |
| core | 28 | 2e0c41f66ee7a9fddbc517a3ca75a2ce0cf2efd1 | afa830d8f66daff98b85aa2bcda76e63d97a73c9 | yes |
| core | 29 | 5feface0d48ba7a6a5eb2b7a2cac99f983afa6b8 | 2e0c41f66ee7a9fddbc517a3ca75a2ce0cf2efd1 | no |
| core | 30 | 0d7b0d7059e07d3cb204f4f47901ee759b92bc9b | 5feface0d48ba7a6a5eb2b7a2cac99f983afa6b8 | yes |
| core | 31 | 537e9da59e7df337fa39897d0b583ce0c12d3ed9 | 0d7b0d7059e07d3cb204f4f47901ee759b92bc9b | yes |
| core | 32 | c25923f36965d83e46f11fd3609a359cc10a8601 | 4d3ad96c18db412d68b3473570152f9a14a741ce | no |
| core | 33 | 74c49b2a58f78526c6fc86f250e6ffca91afac8d | 3097f0bc9b23f4c4cba2c731c4f6774747c159ea | no |
| core | 34 | c0ecd70e6ff9e92ee686671c7e0f152ab643f25e | 1a96a5d6d0e73622bca14375efbb475e7c408123 | no |
| core | 35 | a285f8e965a0495b2061738ca63e73bc401b1ef0 | c0ecd70e6ff9e92ee686671c7e0f152ab643f25e | no |
| core | 36 | 94f2801471133ee1f5b341808d2537d239703952 | a285f8e965a0495b2061738ca63e73bc401b1ef0 | no |
| core | 37 | 517eac3e6d7f3dc86f1066bf7752704f164e455f | 94f2801471133ee1f5b341808d2537d239703952 | no |
| core | 38 | 8630cfd34a211b0d8135dbd79244a1fab4780b1d | 517eac3e6d7f3dc86f1066bf7752704f164e455f | no |
| core | 39 | 4c5393f2e5d1ccc35501bb072ac09e5b8301ccdc | fe2b7c3dbc2e8c7e67642ccd7e4ba118dad484be | no |
| core | 40 | 6350dfa900b11de442bc562564884037ca8bc4f6 | 56c64e52c778b9e09d75b36b0ba4b6e2dddce0ff | no |
| core | 41 | 78f3dfa0c40bdb1e0f145e75c309f28f4e8cc31e | 6350dfa900b11de442bc562564884037ca8bc4f6 | no |
| core | 42 | bd97b93db80298570bce6a0197c62d78a4d5134f | b28c1f69334191ade62357d01c248742afac24b3 | no |
| core | 43 | 3b4a7f9ba6ed01298324d73e2e625324ee4a39e7 | 09509163baaba140fca2633930a6632f05830246 | yes |
| core | 44 | 0adf671a98b6171099b19e8d5d0d363421c8b451 | 67acc9669fdaca388fcf2078413827941993b777 | no |
| core | 45 | 643d525452a678533e5f0b09a1a829059ff932c9 | 0adf671a98b6171099b19e8d5d0d363421c8b451 | yes |
| core | 46 | 073595e900bc7844596f0c5335566d2135e95acd | 659be2949994527b45fd8677d3bc8cadd9a60b4d | no |
| core | 47 | da89985a5a89bf069269ab2cb59cffe3d201b661 | b7eeccb603b119c14b8d1d0efd6b5edc723d690c | no |
| core | 48 | d561731ba4a9d78556ec33e35b76b420ee8092de | da89985a5a89bf069269ab2cb59cffe3d201b661 | no |
| core | 49 | 724fd5eafe65d029c9b9221ba7374c16f4d17090 | 8314743abec3106c21c364cfc2976713af245325 | no |
| extension | 50 | d048dcc7049653c40d7239c8516297341bd7f392 | 23de2d537559d2e463f04a50d687e0321aa8ad59 | yes |
| extension | 52 | a32250cc2886c177fc852dfc069022e653178011 | 40f58ea35cad19ee54e37f38b38d03a1f5d1d158 | yes |

## Ineligible candidates (replaced by the next one)

| rank | commit | why |
|---|---|---|

## B1c pair list: seaborn (frozen)

Walk from 54aeb181a1aae54f8bba1c5c79604783956dc198; history rule; stop: 15 breaking pairs reached at rank 55; candidates examined 56; core 50 pairs; extension 1 breaking pairs; breaking pairs in all 15; ineligible (replaced) 0.

| part | rank | parent | commit | breaking in S |
|---|---|---|---|---|
| core | 0 | 9087437ad28e872ff73e5ff10ce6c2e7d511d650 | 3ef2a0f9580e5a4715be878c73751454089c945d | no |
| core | 1 | a42b894229c14825660ec72f4ead5760076ff9e9 | 9087437ad28e872ff73e5ff10ce6c2e7d511d650 | yes |
| core | 2 | 58e0b0511dc157d8bcceb4064725fe296c938832 | a42b894229c14825660ec72f4ead5760076ff9e9 | yes |
| core | 3 | 7780305bae63d8be3416858ac35f6fa706bab4d6 | 58e0b0511dc157d8bcceb4064725fe296c938832 | yes |
| core | 4 | 515286e02be3e4c0ff2ef4addb34a53c4a676ee4 | 7780305bae63d8be3416858ac35f6fa706bab4d6 | no |
| core | 5 | 9276e22a424fe2c834eff85231d0c916e293d613 | 515286e02be3e4c0ff2ef4addb34a53c4a676ee4 | no |
| core | 6 | b6737d5aec9a91bb8840cdda896a7970e1830d56 | 9276e22a424fe2c834eff85231d0c916e293d613 | no |
| core | 7 | 824c102525e6a29cde9bca1ce0096d50588fda6b | b6737d5aec9a91bb8840cdda896a7970e1830d56 | yes |
| core | 8 | 129ce703052ff56f27014a0d8e4e6203b531b7a8 | 824c102525e6a29cde9bca1ce0096d50588fda6b | no |
| core | 9 | 16c025dcdcb5010b014dbca473673c78f4c594d7 | b9333f900cc6c27e4f39dea57e0a034ba82ebf8a | no |
| core | 10 | f7bd65f430794b9eaebebf509a1c0bfead0d6e0f | 16c025dcdcb5010b014dbca473673c78f4c594d7 | no |
| core | 11 | 3fd4146781e56a06065e509f6ce76118e9c33d5f | 1b09ac4f1900317a88db742660faf47d8e71b72d | yes |
| core | 12 | a48601d6bbf8381f9435be48624f1a77d6fbfced | 3fd4146781e56a06065e509f6ce76118e9c33d5f | no |
| core | 13 | 971f47e9c1e69c6f14e42d3c0da8aec884f3352b | a48601d6bbf8381f9435be48624f1a77d6fbfced | no |
| core | 14 | 2d9bb4f82e36a8fded638ff6b044c4a540567181 | 971f47e9c1e69c6f14e42d3c0da8aec884f3352b | no |
| core | 15 | 5666389e1090d3b31ff1c97dca4be04f10e7ecc6 | 2d9bb4f82e36a8fded638ff6b044c4a540567181 | no |
| core | 16 | bf0cfec0627bee4b757f033ff504c0a520a3cd5b | fc03c5d4e11126ff88a28da54bca3a2b691c7cab | yes |
| core | 17 | 64ef8cfd563c41341c0309518755ed89c0e1315e | bf0cfec0627bee4b757f033ff504c0a520a3cd5b | no |
| core | 18 | 804662d1fd00008d596cdad2bc0b76593803d984 | 0b6d6535fb124911ed4f4e74b979e7678f24952e | no |
| core | 19 | bd480f6280007b2ae6910ce4ee689f213f7a7e10 | 19deb36e17bb1d91a73800c61a8f0381d7f2bf79 | no |
| core | 20 | a69eb55f2d89b00e1d31b9c9ec29982fe0a187cb | f9827a3ae2a998aeeb97d1931ae03f8a3f7109c2 | no |
| core | 21 | e1e36cb1c5f02143d33107b5dfe4ec60527c3bf6 | 7231fc24f6251fbc4b4757a56af7a0622a5b12f5 | yes |
| core | 22 | 8735494e4cd37ee781500e50554df2f3be2ead41 | e1e36cb1c5f02143d33107b5dfe4ec60527c3bf6 | no |
| core | 23 | 3733590d86a7f2c2a95cd9940a34aa7df5f5a3d2 | 8735494e4cd37ee781500e50554df2f3be2ead41 | no |
| core | 24 | 11d41696149feb2d3d8c1c5f9a5e98357285af03 | 3733590d86a7f2c2a95cd9940a34aa7df5f5a3d2 | yes |
| core | 25 | 5d9f37159bbd3ac44c8c8a06825583ba25648525 | 11d41696149feb2d3d8c1c5f9a5e98357285af03 | no |
| core | 26 | 55c8dc51884f86f94c0e018799c21b8436d33d72 | 5d9f37159bbd3ac44c8c8a06825583ba25648525 | yes |
| core | 27 | 3a778baab571e11aebcca82ef4d2c3ba41798e5b | 55c8dc51884f86f94c0e018799c21b8436d33d72 | no |
| core | 28 | 242a3312b6742f5b255c7ad6bccb7228839c9419 | 3a778baab571e11aebcca82ef4d2c3ba41798e5b | yes |
| core | 29 | c44bce1035ee6f004ffc73a41d7d9e8e2b9a1cd8 | 242a3312b6742f5b255c7ad6bccb7228839c9419 | yes |
| core | 30 | e336f11eb3bdb12ee7ddcd108a4651132c123267 | 17f9788a2f063ca94b5068ffefbbde9eba4c604d | no |
| core | 31 | 0ebc82e8580caab55eb7af1f66220eab6654af97 | e336f11eb3bdb12ee7ddcd108a4651132c123267 | no |
| core | 32 | db7ae11750fc2dfb695457239708448d54e9b8cd | 0ebc82e8580caab55eb7af1f66220eab6654af97 | no |
| core | 33 | e75e303b747ebb9b573d0ddfbd08a141f305d373 | 72faf27f440522fa558df33258ae9b4ea59e161f | no |
| core | 34 | a47b97e4b98c809db55cbd283de21acba89fe186 | e75e303b747ebb9b573d0ddfbd08a141f305d373 | no |
| core | 35 | dce8afd4a7d4145b04d897bf5ad61a72c99d624e | a47b97e4b98c809db55cbd283de21acba89fe186 | no |
| core | 36 | 9b0baf65c879889489a4cce92aef552536e571eb | 623b0b723c671e99f04e8ababf19adc563f30168 | no |
| core | 37 | 557b0d29cdeae9703576f4bb0eb73dd997a1e4a4 | 9b0baf65c879889489a4cce92aef552536e571eb | no |
| core | 38 | 29daaf3aee256926ef242d5b5fa1f2996fd1f687 | 557b0d29cdeae9703576f4bb0eb73dd997a1e4a4 | no |
| core | 39 | 7b70380829417c82478e9c67efc7cd1e5f1b8cb1 | 29daaf3aee256926ef242d5b5fa1f2996fd1f687 | no |
| core | 40 | fd09815eed491edad014c88aea814396d3e3ded2 | 7b70380829417c82478e9c67efc7cd1e5f1b8cb1 | no |
| core | 41 | 10c3ed87a42bcaed74b115252eeb4b88ebc1597f | fd09815eed491edad014c88aea814396d3e3ded2 | no |
| core | 42 | bf9fcb307533fad2031ab556f5f0e896bbc31e8d | 0f5182ee01d28f2daeee805c7d4deb4a05b30bf0 | no |
| core | 43 | 72710354ecc8470683e15f452ba0af841464e84a | 5e565d2a1d8e155a9e54bb93d6e0fc2b310ec336 | yes |
| core | 44 | 4a9e54962a29c12a8b103d75f838e0e795a6974d | 72710354ecc8470683e15f452ba0af841464e84a | no |
| core | 45 | 87e097275ce468db8f18c80ef8970310cfef1fe8 | 4a9e54962a29c12a8b103d75f838e0e795a6974d | yes |
| core | 46 | d25872b0fc99dbf7e666a91f59bd4ed125186aa1 | 87e097275ce468db8f18c80ef8970310cfef1fe8 | yes |
| core | 47 | 22cdfb0c93f8ec78492d87edb810f10cb7f57a31 | 9bd166565beea99ab2e43a0576c59efab196940b | no |
| core | 48 | c8badb914bb8eaf5ec2578c0ecd434edb1234375 | 22cdfb0c93f8ec78492d87edb810f10cb7f57a31 | no |
| core | 49 | ba786bc14eb255f6b4fb7619c8210c5a8016a26f | c8badb914bb8eaf5ec2578c0ecd434edb1234375 | no |
| extension | 55 | aafd54f21ac749fa24dcdfdb639f4f1585fdc812 | 852ffaf3e28de848c4d07e778c7990924637d046 | yes |

## Ineligible candidates (replaced by the next one)

| rank | commit | why |
|---|---|---|

Run past the stop point and not in the set: 3 candidates (ranks 56, 57, 58).

## B1c pair list: sphinx (frozen)

Walk from 463fae68e573bed20276007bb89b28d36a8d0069; history rule; stop: 15 breaking pairs reached at rank 56; candidates examined 57; core 50 pairs; extension 1 breaking pairs; breaking pairs in all 15; ineligible (replaced) 0.

| part | rank | parent | commit | breaking in S |
|---|---|---|---|---|
| core | 0 | 754864dd3aa49665e4f11c4d5ec90cf1d031253a | 719237f95cd487f5e858fd122c54a6a3867615aa | no |
| core | 1 | db46f0bea9f4ff03eda55d72f1b37821d1a319e0 | 14717292b096f4107ef8e3781e410ab24bd89bc7 | no |
| core | 2 | 9a08711e0e18c63c609070aa0a79019b4db45a78 | db46f0bea9f4ff03eda55d72f1b37821d1a319e0 | no |
| core | 3 | 2ce6778e9987ba54ebedb0ca5a27c9bed0082b83 | e8ab5cf1c57d106f57cb6c77b60dc4a5ae2c9a37 | no |
| core | 4 | 85a12e255a81eccaabd6caab733efca67efa373f | 78148440556d3e5962771c1025c85b253ccd73c8 | yes |
| core | 5 | bda34f914dcc8bab2638598cddf56424d9b73881 | 6c9e3209c4ebc81c7c09f6a30eeaa4651f32f461 | no |
| core | 6 | 90fd2a2648a77f0f9a4a8737fb38c87f75c69e73 | bda34f914dcc8bab2638598cddf56424d9b73881 | no |
| core | 7 | f92316a2f56ce66cc1b74a2939a5db723a1a2b71 | fa172eab80eb1238ac64390eb15c6273acfba5c7 | no |
| core | 8 | 5b3d92e7c69330bc598f025fc275d07d6294e883 | 5f88652a5ec7f9d96455c06b59bd63416631d012 | no |
| core | 9 | 667925d2f3f81e34b4570be7b24b4bb95e8604a2 | 67047523bf3ac8b18ced45034fce801bedce4799 | no |
| core | 10 | df5e28474a9a4d4b2673695e070643ef4b9a313e | 667925d2f3f81e34b4570be7b24b4bb95e8604a2 | no |
| core | 11 | 3fc158804ccca39bbc159abc5e46729b088f26f0 | df5e28474a9a4d4b2673695e070643ef4b9a313e | no |
| core | 12 | 3dddb1c53aa86b72febf1ab9db7c683beab3aa07 | 3fc158804ccca39bbc159abc5e46729b088f26f0 | yes |
| core | 13 | ab5d43c0ba7ac426d7fa6de9dd9bd56adfeef196 | 7715d6f50e6d9559787a1b10553fbc5b95aa03cf | yes |
| core | 14 | 4bed65e18f14c98ce96d576bfd695e17cf7f18e4 | a1b80c795ba2ca9f2f2d5d763f8d1700a46273f7 | yes |
| core | 15 | 556a5f1095135657360cd45d76ec72db4b4611bf | 4bed65e18f14c98ce96d576bfd695e17cf7f18e4 | yes |
| core | 16 | 25eb929be2fec7edd497d97ef8699291adc8e32d | 556a5f1095135657360cd45d76ec72db4b4611bf | yes |
| core | 17 | e00e771b65c5960e57b9dd67599302f78127d0f9 | 5d3bb2e3b7c47e4ecd540c657018f16b961c821b | no |
| core | 18 | dfe9c2c98c490cc26277bb0f5aa414a0ca85bd01 | ead64dfda8598a48c90f03f8dd80f68a16b9dfa7 | yes |
| core | 19 | 1883c0dfc4169639d3f5952080fb87edf0ce39da | dfe9c2c98c490cc26277bb0f5aa414a0ca85bd01 | no |
| core | 20 | 9b8dce66cd681222f4edb5bb47ff3912093beac4 | 00d5f48bebdb4bbea67dcd28c9435b7386955f93 | yes |
| core | 21 | cb3fbe2a23d5019d739de9733da8e49b3c320eaa | 087d77c823e2a08165dd3846f8ce62c9bdc3c430 | no |
| core | 22 | f25cfdd2d58c59c009118fb15ca9418e455e4006 | 8dd3d886ef8f56c8dd65e8dfc2c086208977807a | yes |
| core | 23 | a7bab7e9ec46194b435328945d2b2191dbbb827b | 3d79d84405e329d3447da62457fc95f4c0b84f38 | no |
| core | 24 | b98e1c12815bd99c0c92399bf899e69513307685 | a7bab7e9ec46194b435328945d2b2191dbbb827b | no |
| core | 25 | f82de0351d8ec451708482bd54454523744c3604 | b98e1c12815bd99c0c92399bf899e69513307685 | no |
| core | 26 | aae9c4509fdc610111a50a3aa792567fa8688274 | f82de0351d8ec451708482bd54454523744c3604 | no |
| core | 27 | 345f0686385a324738712fa2681d824b71aebb05 | aae9c4509fdc610111a50a3aa792567fa8688274 | no |
| core | 28 | ab832026ff34882633c6d659bb53e9fd2a4716ce | 345f0686385a324738712fa2681d824b71aebb05 | no |
| core | 29 | 69915e14cce11c73d137710962d598900bb4e607 | ab832026ff34882633c6d659bb53e9fd2a4716ce | no |
| core | 30 | b92a4ed1e6657bef7b1f3ec58a1fec697317bd25 | 69915e14cce11c73d137710962d598900bb4e607 | no |
| core | 31 | 1adc61a7a21599663ece655724018968be80ac2c | b92a4ed1e6657bef7b1f3ec58a1fec697317bd25 | no |
| core | 32 | 149fb443bd3de1f05e4bbf5bbfe0ba6e63904ed3 | 58293c230336e494d4f0f6ca329c4b22b36275a8 | no |
| core | 33 | 193b12427b44d97ccd2cacf537b3ed78335ed334 | 149fb443bd3de1f05e4bbf5bbfe0ba6e63904ed3 | no |
| core | 34 | dd67c7ca88aa0099e6ae7b6f7f5e6bfdae692a6f | 193b12427b44d97ccd2cacf537b3ed78335ed334 | no |
| core | 35 | 16ff1fedbbb9346805e7483d7307220a13d206d9 | dd67c7ca88aa0099e6ae7b6f7f5e6bfdae692a6f | no |
| core | 36 | 56b4c5002679b05900e3a06662962b60ed92175c | 16ff1fedbbb9346805e7483d7307220a13d206d9 | no |
| core | 37 | 7b4164a5f2b64781475e64daf2d05cce2a0261d8 | 8949df498fdf70acd3412b85ce42f20d0b4a0cdc | no |
| core | 38 | a15c149a607a1dcbc07e0058108194726d382d9f | 74c16867892ba222fc22c094bb707dc335c01cd2 | yes |
| core | 39 | 3f63a1420daf7542b3bab7bf10cdbc837dd16b74 | a15c149a607a1dcbc07e0058108194726d382d9f | no |
| core | 40 | b9641ae82d968d4348bfee06b42c69764c1024bc | ca043c3ccdc88ae5d30e4527382fe0c8bd5e2a88 | no |
| core | 41 | c384ab96c328c3abc91b39c9e3e527863df30af1 | b9641ae82d968d4348bfee06b42c69764c1024bc | yes |
| core | 42 | f1edefee452c943cd5feee6158dfc88eaaf86b71 | c384ab96c328c3abc91b39c9e3e527863df30af1 | yes |
| core | 43 | f2bf37dad05f078a4881b7a02d8c709b63fd08b2 | f1edefee452c943cd5feee6158dfc88eaaf86b71 | no |
| core | 44 | 711eb2b34ae7e293eba7d14609e1c5b583888b80 | f2bf37dad05f078a4881b7a02d8c709b63fd08b2 | yes |
| core | 45 | 9c4902f0908d6b896f7b07ec75fd23e3b53f6ff0 | 711eb2b34ae7e293eba7d14609e1c5b583888b80 | no |
| core | 46 | 5cf62e55c96824545c157372d741b595d8c98c7f | 9c4902f0908d6b896f7b07ec75fd23e3b53f6ff0 | yes |
| core | 47 | ea53cd47db079e6d0f133a25d18558119974eda8 | 114093cff01562a6a50f8c88b59c7b2fed52a39a | no |
| core | 48 | 88f7fa95fee90382bdc65ccf80b7add980372c63 | c188e3f24374c2277345e75b342c2e9f09445df3 | no |
| core | 49 | 97f2fb2e13cb78f3d1788bee8f0bc24b21986e5c | 88f7fa95fee90382bdc65ccf80b7add980372c63 | no |
| extension | 56 | 6b136f9b9162acdfc9eb0331fe05a8d464c78992 | e1bd9cb3863cd1dfeaec9729dc6c842ef0f7a1f7 | yes |

## Ineligible candidates (replaced by the next one)

| rank | commit | why |
|---|---|---|

Run past the stop point and not in the set: 3 candidates (ranks 57, 58, 59).

## B1c pair list: sqlalchemy (frozen)

Walk from ffc3b6dd2e6ec55c66cb36e9bf494106a5a6ba5a; history rule; stop: 15 breaking pairs reached at rank 63; candidates examined 64; core 50 pairs; extension 6 breaking pairs; breaking pairs in all 15; ineligible (replaced) 0.

| part | rank | parent | commit | breaking in S |
|---|---|---|---|---|
| core | 0 | 5b470bec3440c30f7d2d9cc49bcbc844aa304a99 | ffc3b6dd2e6ec55c66cb36e9bf494106a5a6ba5a | no |
| core | 1 | 634c911a6d6a0d0aee1521bfb901b5dca35c78f1 | 4139fec99dd6a14be91d554b73754ad225a8b847 | no |
| core | 2 | d4f6c93807963f867d16b95bb309c9a4548e55ba | d2b1c0b9b100ec7a5c8a6482092abb0d935c2f1c | no |
| core | 3 | a69c5c409d9411dab61e6cfdc85739ecd15df1d7 | d4f6c93807963f867d16b95bb309c9a4548e55ba | no |
| core | 4 | 6e870776cbf298b541877af9b6caf73bc86b379e | a69c5c409d9411dab61e6cfdc85739ecd15df1d7 | no |
| core | 5 | d633a7a7bc7561ca55ba73e44b9c719427b4b4f7 | 01967ef059e052a2da06df3e3b5265d56bec702d | no |
| core | 6 | d5bd41075910218d6d22b9cfe4a45e1dd306eedb | ff4420aa357752fce1ad12ca67b0e646ade187ca | no |
| core | 7 | 234c49bb255c8ddcadd73a132028cb72d5eb9a89 | d5bd41075910218d6d22b9cfe4a45e1dd306eedb | no |
| core | 8 | 3d51a6b47610c97965f54c5de7475429bc0e3953 | ddeb0f317f6fc5b2d2b1e2a6376e39d37326f88a | no |
| core | 9 | 62e7de3e5c00ee2f772470cbbdeadd83c43b412b | 3d51a6b47610c97965f54c5de7475429bc0e3953 | no |
| core | 10 | 3a72f78bfbddf503752e2b8c2f470d2f43b5c5a3 | 62e7de3e5c00ee2f772470cbbdeadd83c43b412b | no |
| core | 11 | 05f32b3e0a628b39721e1f1b5185e23a45dc20b0 | 3a72f78bfbddf503752e2b8c2f470d2f43b5c5a3 | no |
| core | 12 | ba12aa03c46530fd47cfca2173676960a69bb31f | 05f32b3e0a628b39721e1f1b5185e23a45dc20b0 | yes |
| core | 13 | 0be8efc7a100b2713bcae591f55cb53d3800152b | ba12aa03c46530fd47cfca2173676960a69bb31f | no |
| core | 14 | 482d46a377ce177fc3c553b4dede1f8b6a0951d5 | 0be8efc7a100b2713bcae591f55cb53d3800152b | no |
| core | 15 | f2554ddd34aa1a0adc4bd35dd7e2a4834500c421 | c59306ff3246bdc17754857281d48d4491d091aa | no |
| core | 16 | 121d0cde4679845a37f39ea36fa16cb2039a82ce | 3c7476cfd650e579fb28a9d769c5677503d675ac | no |
| core | 17 | d3102a6dfb56e34b480466fa11807a523209c9ef | 121d0cde4679845a37f39ea36fa16cb2039a82ce | no |
| core | 18 | 82ba0ec0075d12f307bafa3445a38520b4fcc434 | d3102a6dfb56e34b480466fa11807a523209c9ef | no |
| core | 19 | fb3b47d9eb54ae99721ededf115342177fa5aefd | 82ba0ec0075d12f307bafa3445a38520b4fcc434 | no |
| core | 20 | de83fa72d787136785624fd8981e1d71e9f427ab | 9a0adaf9abcba20df7c7fb84830e952ef987e620 | yes |
| core | 21 | a2ba6e5c719d9e2095a7e06e4a5490861e70839e | de83fa72d787136785624fd8981e1d71e9f427ab | no |
| core | 22 | 19a6d8f6fabe4a9749eb829a918a75897bf3ac9f | a2ba6e5c719d9e2095a7e06e4a5490861e70839e | no |
| core | 23 | c24215469ab9c080eaf9de001c025243506db69f | 11bcd5cc95deeb64e5f7c61a3c7b38f7fea8c05c | no |
| core | 24 | e9c8300f2c10503851c5de0a3285f78fcb8995d7 | c24215469ab9c080eaf9de001c025243506db69f | no |
| core | 25 | 11646dc0055105a02c882124cbb0cf32202c3714 | e9c8300f2c10503851c5de0a3285f78fcb8995d7 | yes |
| core | 26 | 36892d819240c0681a6c08df9752419f91009503 | fd7010cb1ee96f4f06b179e0a72c568bd8abdaba | no |
| core | 27 | 57c76e6678c3f6f6fe1b03bbdd84fd986d7835e5 | 36892d819240c0681a6c08df9752419f91009503 | no |
| core | 28 | 81c2eaac88816f783f309e67c893559c01408dd6 | 934c55201b9dce67cef6ad805b2fe833f7415abd | no |
| core | 29 | 004bab376fd769cb33efa128071459a0dd480eec | b7dab5e34015b4977db4a567c8989c1fe6fface8 | no |
| core | 30 | 1c80d10e47e4c37937dbffaee2bfde11dc0f441d | 004bab376fd769cb33efa128071459a0dd480eec | no |
| core | 31 | 5961e52cdf19343586cb795b5126e06752c5dd2f | 274adcbd2d3f82ea12f143256aaa7ea434f3a8ce | no |
| core | 32 | 85cafd1a131fa8afeeeab23151940480b3fb0042 | 5961e52cdf19343586cb795b5126e06752c5dd2f | no |
| core | 33 | bef5d9a8c2db8537d6d039aa2946f47187166159 | 85cafd1a131fa8afeeeab23151940480b3fb0042 | no |
| core | 34 | 5462cec4c5b97ae9c1cefc0a0e022d49273b32e0 | bef5d9a8c2db8537d6d039aa2946f47187166159 | no |
| core | 35 | 38f2d0c3882e932d9eb46701c2c9f704c7f057e2 | 5462cec4c5b97ae9c1cefc0a0e022d49273b32e0 | yes |
| core | 36 | e9884177c0b17257bf891f7d80deabf228080258 | 0770f6e96ba40b192837d5191dd95e9a5838cef3 | no |
| core | 37 | ed3e2447da6bccce8bf46a1c0195f05371984d81 | e9884177c0b17257bf891f7d80deabf228080258 | yes |
| core | 38 | 21ab0f42499ea22a423cd12a0120ff0f0ce4e378 | ed3e2447da6bccce8bf46a1c0195f05371984d81 | no |
| core | 39 | 8cc15c395cdd09fbc68c9f090c111fcbd1744f66 | 21ab0f42499ea22a423cd12a0120ff0f0ce4e378 | yes |
| core | 40 | 38ea52434c97eda858f6446d13d95c1598d08fdb | 8cc15c395cdd09fbc68c9f090c111fcbd1744f66 | no |
| core | 41 | 6bc7201debb84577960c8fb157ad8555b2dc8dc3 | 38ea52434c97eda858f6446d13d95c1598d08fdb | yes |
| core | 42 | f35da7e2b9349a08b8de1f6bd3b07c8bf8616790 | 6bc7201debb84577960c8fb157ad8555b2dc8dc3 | yes |
| core | 43 | f56417b858d992555c15306a7b097c659f6dde53 | f35da7e2b9349a08b8de1f6bd3b07c8bf8616790 | no |
| core | 44 | 140356a250eb6da88326ae958cb997af86e2aa71 | f56417b858d992555c15306a7b097c659f6dde53 | no |
| core | 45 | 16d00eca61cfc690b2709642f4a2656fb6424875 | 140356a250eb6da88326ae958cb997af86e2aa71 | no |
| core | 46 | 4a1118cc5b277cc9d7c26125c81eca07d6d04a13 | 16d00eca61cfc690b2709642f4a2656fb6424875 | no |
| core | 47 | 111a05a35b9fb4e6683bd18d3064634e002233f6 | eb5ef2ac708a6e70ec253d78955d04e20c3c9784 | no |
| core | 48 | abd177230f2c6a8166e07c71010e8e27004b9740 | 111a05a35b9fb4e6683bd18d3064634e002233f6 | no |
| core | 49 | c98166ef40ac7f00d1cfa6e25317a769875a7e1e | abd177230f2c6a8166e07c71010e8e27004b9740 | yes |
| extension | 50 | 4695cf855a8da83cfefcc4b1f86682c7160a2037 | c98166ef40ac7f00d1cfa6e25317a769875a7e1e | yes |
| extension | 53 | 4914050a66d0dcb7ec1e5df5a8810fb0c08f25ce | 94ff306dcc42bace677183649a0dbe942372b9c9 | yes |
| extension | 55 | ebb7993232721731c37e472c8ec42f9f40f19a6f | d1807234f2dadace6b9e1aafaa0e54fd8bae8cab | yes |
| extension | 58 | 3ea271cc9653ef9fe12d26f1911aa8d13386cbab | 9a4b82e798f9658e9edfac7f9fbd07e530b9993f | yes |
| extension | 62 | 61069e6dcb0864f4e217004153ff74fc7a38278a | 2b780d9b9e78fe256a6968ea26980d051be2582b | yes |
| extension | 63 | d9b44cb731bd27e6e82c99a3c0fb598214e8e7ff | 61069e6dcb0864f4e217004153ff74fc7a38278a | yes |

## Ineligible candidates (replaced by the next one)

| rank | commit | why |
|---|---|---|

## B1c pair list: sqlglot (frozen)

Walk from 735aa250ef75684f2dfd666d398b858206a53bec; history rule; stop: 15 breaking pairs reached at rank 72; candidates examined 73; core 50 pairs; extension 7 breaking pairs; breaking pairs in all 15; ineligible (replaced) 0.

| part | rank | parent | commit | breaking in S |
|---|---|---|---|---|
| core | 0 | cb8f96327ef8c34e7d748ba6003a35c3b53d4b92 | 61fc386dc713e281523768d41ff2bb8b5450e751 | no |
| core | 1 | aa702020725f4d1591cfb2d308c72937a38e8fd4 | b54d32f036d4c1158bb889324f4ac6d2846d2701 | no |
| core | 2 | 1e6ac8f4650dda7f29553a2d2a320b4d4035af66 | aa702020725f4d1591cfb2d308c72937a38e8fd4 | no |
| core | 3 | 53868cf81d56a6c15fcf2637e47d0a53e3205022 | ac940f016a1d398137b4d666db0f191e6c4b6d1f | no |
| core | 4 | 840b4823e649e380e1dda30cf21907baebb6c58c | 53868cf81d56a6c15fcf2637e47d0a53e3205022 | no |
| core | 5 | 2960bdd7470f1c21518710ed468466b9bab4bb7b | 840b4823e649e380e1dda30cf21907baebb6c58c | no |
| core | 6 | e7aa310df7aa74891e22394416c1ee6a2a389f9e | 2960bdd7470f1c21518710ed468466b9bab4bb7b | no |
| core | 7 | 11220460d0e78a3c83f14b006239f636e4ddde71 | 18520e2b5bfa3f1d7ed1a261d1bd463132054db1 | no |
| core | 8 | d84f7f3ee1ff50778c93970b086d59692714dcdc | 11220460d0e78a3c83f14b006239f636e4ddde71 | no |
| core | 9 | b4d9e37d84a61eeb78e8d652f697e2e0d4d57869 | d84f7f3ee1ff50778c93970b086d59692714dcdc | yes |
| core | 10 | 38ed0293330047bb5c058bc53d10b6bf6dbcdc34 | b4d9e37d84a61eeb78e8d652f697e2e0d4d57869 | no |
| core | 11 | f8e3d836e1a00697ce4a9a420f276d1e3f89db55 | e3f71dc1a1186ada4b017a5f2498b8c2b0a8a25b | no |
| core | 12 | 0695e224a8b021dea96c10d923ec8ae71393bcfb | d9b2b9660be8a6b77a0bb0475f6bf0509c6c6aa0 | no |
| core | 13 | 4b01d2ba95358e3746a4cd33541ff252e571f80e | 65a0e22447fcca9ea4a89f6167954fbb872c8e6d | yes |
| core | 14 | c4090855c9457971083e43e6e781e83bbd411c19 | 4b01d2ba95358e3746a4cd33541ff252e571f80e | no |
| core | 15 | b3b6c57cea516bf8f76c6262b308d86dff82ca1b | c4090855c9457971083e43e6e781e83bbd411c19 | yes |
| core | 16 | 2be1e0e2addc0ef01cfa3fd3cf2ef751cdbf411d | b3b6c57cea516bf8f76c6262b308d86dff82ca1b | yes |
| core | 17 | 1d40af146d77dcf890ae18c1a59e649bf0862db3 | 2be1e0e2addc0ef01cfa3fd3cf2ef751cdbf411d | no |
| core | 18 | a97ebe1ec304244ecc69e62a1936135aab5ccdb8 | 1d40af146d77dcf890ae18c1a59e649bf0862db3 | no |
| core | 19 | afd6b6946267b0b1100f48b299f3d44ff9a13767 | 8bd768664197fbd0ed86158c0eca955c14f43328 | no |
| core | 20 | d01e9461a7a3fcbe50a965c7a2ddf55d41aca97d | afd6b6946267b0b1100f48b299f3d44ff9a13767 | no |
| core | 21 | d2fbb215ff6bd548547a151e8838c277aad076c1 | d01e9461a7a3fcbe50a965c7a2ddf55d41aca97d | no |
| core | 22 | 87b14027372c3820cbf6c89bc8adc2cbf8963404 | d2fbb215ff6bd548547a151e8838c277aad076c1 | no |
| core | 23 | 4c11d07af4b533274cabbcae9271234e9a0b039c | 87b14027372c3820cbf6c89bc8adc2cbf8963404 | no |
| core | 24 | 981e492413740f7740d2b0288e3da5b4028c767e | 4c11d07af4b533274cabbcae9271234e9a0b039c | no |
| core | 25 | a313c8bee143b4b92c9a068fef72a5fd512bba61 | 981e492413740f7740d2b0288e3da5b4028c767e | no |
| core | 26 | 8d9f5d08cce4b72b4df1a8f6394c2aa043cc7de8 | a313c8bee143b4b92c9a068fef72a5fd512bba61 | no |
| core | 27 | b85a8c8b0d107410f6689c2ddad0921dbff9ddad | 8d9f5d08cce4b72b4df1a8f6394c2aa043cc7de8 | no |
| core | 28 | 20fa8aedc48fccb780b973987908db63d0f76895 | b85a8c8b0d107410f6689c2ddad0921dbff9ddad | no |
| core | 29 | 32a9297a24f06035293a2a3e935a7b65ece25755 | 20fa8aedc48fccb780b973987908db63d0f76895 | no |
| core | 30 | a3884168f639633fa8f64334bf63e4b343bedfe2 | 32a9297a24f06035293a2a3e935a7b65ece25755 | no |
| core | 31 | aff6c37d1c7ea4c0853f33c0b1ced8af5ec69a52 | a3884168f639633fa8f64334bf63e4b343bedfe2 | yes |
| core | 32 | 302ef23e265beb254e9f509131d9e5ebaf980e6f | aff6c37d1c7ea4c0853f33c0b1ced8af5ec69a52 | no |
| core | 33 | 284ea43fe773762a1aa1556171bbb4c03a197788 | abacf31d7b12b3bd70cd4a70b25cfcd2ad6c1f0a | no |
| core | 34 | 60c1f4b7d8f488b6b8e3eaf5086e400950a2b02b | 284ea43fe773762a1aa1556171bbb4c03a197788 | no |
| core | 35 | 29126817b38894518ddecb9531fa9ae07a1d934e | 1d0e3f34864037c54cf6bdf45af594db62ad7319 | yes |
| core | 36 | 285f6077a4196063eb1c6c9c8fca1c56480452f0 | 02562228357e7d933ef66e27c56e257b88faad8f | no |
| core | 37 | 8c3b9893f72f0913fa0a8a4188d55c8cc6692ad5 | 1a782c55a8f2bad4ac9ca7e28b1a1b1164840894 | yes |
| core | 38 | 4ef067cff468c08f69cb84b4bab15f4b991da9e2 | 8c3b9893f72f0913fa0a8a4188d55c8cc6692ad5 | no |
| core | 39 | 8b6ff9386ddf4f6f8e3120a21f1991a384e60abd | eeece5a564e2d5c37b73d172843e7cd437406c42 | no |
| core | 40 | 99940ea16df4827cc23a942a8fe7e24ab09ca907 | 8b6ff9386ddf4f6f8e3120a21f1991a384e60abd | no |
| core | 41 | 9beb769dbffdbabc73b4459137ce2be21678765f | 99940ea16df4827cc23a942a8fe7e24ab09ca907 | no |
| core | 42 | 9bc418af0e03220a6eb5289a009bd79328e7cfd1 | 9beb769dbffdbabc73b4459137ce2be21678765f | no |
| core | 43 | 06c7b3dd7b656ff5ed80337ee668cf58318e002b | 9bc418af0e03220a6eb5289a009bd79328e7cfd1 | yes |
| core | 44 | a070393d34aae2fda84f70896a3c3d90820720b5 | 06c7b3dd7b656ff5ed80337ee668cf58318e002b | no |
| core | 45 | d40aab737ef5eab6f8fee3ced3b26fbb9a391bfc | 7a759449f70d13059a1a06714c612ea7b52bb78d | no |
| core | 46 | 59e970284f93b780f6e2886471e35a01087a34ee | a470787be21812ba235963c41f23107e3502c00b | no |
| core | 47 | 90d44b8556a19ddf8d4d43395a39f589a42ab748 | 901a67882871b9eb27ad9dfdd23380c0fca4cf1f | no |
| core | 48 | 5a376abf51ad3804f20f7763b69e5a8400ca0d19 | 90d44b8556a19ddf8d4d43395a39f589a42ab748 | no |
| core | 49 | 539b1125dbe698145057a58efaff2eb7ae2dfdbd | f5cb53d6d06e8dd7e7521b35d7294d7c9fa5d293 | no |
| extension | 53 | b6aebcde1f6722142dbd812715cc5db6e5dc54f4 | 76004d7f33b2365e5e0d66917c18422070fda129 | yes |
| extension | 61 | 4b84b4d4f3e91e4f64721cb72e0590e4de72aa46 | 4eb2c99a150f56c9048a3ddf6c71dded86597362 | yes |
| extension | 62 | d3110c5c2c1eb6c1da6b4e3dc20652c08c8d4691 | 4b84b4d4f3e91e4f64721cb72e0590e4de72aa46 | yes |
| extension | 64 | e27b7654a9d710e29da6f42994de845a99444c84 | 3ca824895ef423f7895fb13d72357548c0f1f367 | yes |
| extension | 69 | 5bd170049d9d4d079e7200f55eaaacde294d1ca1 | 5cfb5997a99010940138670adf3d6b34ac5a0a08 | yes |
| extension | 71 | 64d6f59a4981d35f362fecc615a4e3ce764bebb7 | 56a66cddf65e83080ae6534824136575bf192274 | yes |
| extension | 72 | 70951c72dff3fb694040353e8db330756a242a7a | 64d6f59a4981d35f362fecc615a4e3ce764bebb7 | yes |

## Ineligible candidates (replaced by the next one)

| rank | commit | why |
|---|---|---|

Run past the stop point and not in the set: 5 candidates (ranks 73, 74, 75, 76, 77).

## B1c pair list: xarray (frozen)

Walk from f1a2c08f21a8237c082913fcad2d77469448cf4c; history rule; stop: 15 breaking pairs reached at rank 80; candidates examined 81; core 50 pairs; extension 6 breaking pairs; breaking pairs in all 15; ineligible (replaced) 0.

| part | rank | parent | commit | breaking in S |
|---|---|---|---|---|
| core | 0 | 568f3c1638d2d34373408ce2869028faa3949446 | 95a37d95fbc67de140f268ff793741acc2fe353e | no |
| core | 1 | 68e6d35e1f2a860a7544575321a38232c11ba06b | fa01fad6f56f77f8e76857f23bc28da95d145090 | no |
| core | 2 | d21d79e91646c883a2daff8faeb7f948080e73ed | 15ed8e5256317e9ef8e81c8e074c8816d0e7fa1e | yes |
| core | 3 | 8a96426bae2dc56262b54c3482a79530920da07d | d1fee0902eb88ca768d3f57eb33f0e3b534b2908 | no |
| core | 4 | 7f6add6e2a425642b78905ea0e2102035999fdb3 | 34efef2192a65e0f26a340ae305b0d3ed9e91b19 | no |
| core | 5 | 59e98f1efddcd866a4ba43634fe61c4893504cb4 | 42836f391d82506ae4ec4f7c824a166e9358de8c | no |
| core | 6 | 63002881dc96809cc6b4bc810b42b83dacdef621 | ba27c6acd6e29e6322c30715a4bcde3c34edcd37 | no |
| core | 7 | 50d00090c59fcdf447021a3173747680081de865 | 63002881dc96809cc6b4bc810b42b83dacdef621 | no |
| core | 8 | f3b83ed57aea0b593c46c93f15d80bf851a4e757 | 634a857c0b113a242c4732eaff1d9f4a5dd7fc34 | no |
| core | 9 | 83ccfff46464773d6774d01d14451933ca4c5126 | 8b961e46c0b1aa675784d8c3a0d4e6e281cacea6 | no |
| core | 10 | 85deeac8da5f0358effaf930502183928441335e | 83ccfff46464773d6774d01d14451933ca4c5126 | no |
| core | 11 | 3cbf960aa1005524b81bd8113e1ae4fbec040b2e | 85deeac8da5f0358effaf930502183928441335e | no |
| core | 12 | d589df1868b9d6ec197a91da7e3acb8670bb7641 | 3cbf960aa1005524b81bd8113e1ae4fbec040b2e | yes |
| core | 13 | 2c1058345e26d095cdf7fe71835074ff4c49ff73 | 58d83876fe9217b6d91d7d000e50065268761052 | no |
| core | 14 | 245be4b8e154c53c287a9fb95d63a72f611980ea | 2c1058345e26d095cdf7fe71835074ff4c49ff73 | no |
| core | 15 | f7b0bd81e326077b1a098e3ade6b073bab5d67ea | 245be4b8e154c53c287a9fb95d63a72f611980ea | no |
| core | 16 | 303748cf47a9ab7ccc184c5bc73ac6e57ea33eba | c303ffc6c683d65e4be532f4765e4e07474cfacd | no |
| core | 17 | fad11855cf8a40231dc17c4aa25b8391ea4e0a37 | 6abb76963c73e7be5b5021f173cabdfe7c562d9b | no |
| core | 18 | 54ef8d2b68fabe0eeba7033d0a7036b98b8ba927 | fad11855cf8a40231dc17c4aa25b8391ea4e0a37 | no |
| core | 19 | e18336fab38600fa4dd81991b573bf62a09ed3b5 | 07430e1e7feebba1d28c22e1a362329dc8d7f725 | yes |
| core | 20 | f20eb7a63876d4a96316042e168213d1eff3a7a7 | 52f19cad67a90b3aa396c59f15a72196614e7624 | no |
| core | 21 | c4b3f1cb27d818baeb2a327e1edaf3ce8b7285ce | f20eb7a63876d4a96316042e168213d1eff3a7a7 | yes |
| core | 22 | 4259dfaabaeaefb62e28dd7c4da90d1ca58c670f | c4b3f1cb27d818baeb2a327e1edaf3ce8b7285ce | no |
| core | 23 | dd6222f01a476caa96630e26d5b02fad6777a886 | 4259dfaabaeaefb62e28dd7c4da90d1ca58c670f | no |
| core | 24 | 7551a7a4fcad82a27b3701cfa0af85f74404a45c | dd6222f01a476caa96630e26d5b02fad6777a886 | no |
| core | 25 | bb076e3499b6e22fee09f82060f92544789a2dfa | 7551a7a4fcad82a27b3701cfa0af85f74404a45c | no |
| core | 26 | bb495f860f60b43750855ac4f0b8d2fa3c4da4f7 | bb076e3499b6e22fee09f82060f92544789a2dfa | no |
| core | 27 | c8affb3c17769121a3a9895f8cfad6ed137a6e0f | bb495f860f60b43750855ac4f0b8d2fa3c4da4f7 | no |
| core | 28 | dd9a46b7a035b9d0a9dad921fb2a4d8c6943d9d9 | c8affb3c17769121a3a9895f8cfad6ed137a6e0f | no |
| core | 29 | 7d00e0a72d38fbf855544032aad275553abc48a8 | dd9a46b7a035b9d0a9dad921fb2a4d8c6943d9d9 | no |
| core | 30 | 0535989c946c6caff0fe67fee4a3a63f47a9354e | 7d00e0a72d38fbf855544032aad275553abc48a8 | yes |
| core | 31 | c0dc71b170f92ed8a02be8a6a2a99ff140bcbf3d | 8805658b41f04cb0f0d14cb3ac9baa8a3ee03b34 | yes |
| core | 32 | b8e3be88464d79997627b69cba43b5caae67696b | c0dc71b170f92ed8a02be8a6a2a99ff140bcbf3d | no |
| core | 33 | 47fbbb68874df5311852684e3b53ef55a7455aa3 | b8e3be88464d79997627b69cba43b5caae67696b | no |
| core | 34 | e42aa6febbe6fca30c8bef020451da21a9ff8414 | 4be6ca4122ef713d69e4713078e45bf39c2c6da5 | no |
| core | 35 | 649e83020616d50269f7a250c25244cc176e07b8 | e42aa6febbe6fca30c8bef020451da21a9ff8414 | no |
| core | 36 | fc0e9b8c73f955f2fd5f89ae5138f620f390c26b | d998eac1e7acf04dbf6f81ebe51247c02d3adb5c | no |
| core | 37 | 0759405fe5be65967200c194225eb03085938142 | 070af11fc07ea8c2bed4c90e17b69b982d09f7c4 | no |
| core | 38 | b741d8cad4555fc3d7db637cfd8d7c03f6c5ab32 | 93a4c03db25e6c4a07b3672ea349f49c5cb707e8 | yes |
| core | 39 | 5101a52d1a88481ed16eb911e3c14369e7649d62 | b741d8cad4555fc3d7db637cfd8d7c03f6c5ab32 | yes |
| core | 40 | d7a6f2bfd88be8518755a24b8a6711645d536337 | 5101a52d1a88481ed16eb911e3c14369e7649d62 | no |
| core | 41 | 2c6a776c4393b71ee9eb879d8a306c82fecda7c2 | d7a6f2bfd88be8518755a24b8a6711645d536337 | no |
| core | 42 | a5d296eaa53f0047ea7d6cd956b39e39aa40672d | 2c6a776c4393b71ee9eb879d8a306c82fecda7c2 | no |
| core | 43 | 729c4fa056e71ffa28a8659e4227fd344a23b8f4 | a5d296eaa53f0047ea7d6cd956b39e39aa40672d | no |
| core | 44 | 9807780dd87c1b750a8544bf0809f32fdb577bb1 | 729c4fa056e71ffa28a8659e4227fd344a23b8f4 | no |
| core | 45 | e37bfbf1bff63476de9e9d95eedbbd66d864f588 | 0436b3bd560f7af9e920a930d853b77c237a1cf3 | no |
| core | 46 | e4f8768f0ab15fbb5b3ad1cb8caa851f9c3681d5 | e37bfbf1bff63476de9e9d95eedbbd66d864f588 | no |
| core | 47 | bd10f9f42601d17ab8dc1106857c75a66638faa0 | e4f8768f0ab15fbb5b3ad1cb8caa851f9c3681d5 | no |
| core | 48 | 97f02b431f85774ab0b00d79aadd81ce4bf11de8 | bd10f9f42601d17ab8dc1106857c75a66638faa0 | no |
| core | 49 | 7426ce70cffa361c96b2794382b288033c133265 | 2f1751df7fb1d7c2baab9f559b220eb37ecc14e0 | yes |
| extension | 66 | ec88c2885ffb5ecdc61c7c739541954785096472 | 7ffdcc7e0bc5d5aee146e3b6e0d733c35e88398b | yes |
| extension | 68 | ab7164c80e8bb0d1d8eb0abce27d219ecf6067a2 | fe40be3950ee6863f469c625875e4d9c7cd0f857 | yes |
| extension | 77 | bb539d8e89fa7601e69fb9dbf849b051c61a3a31 | e6eabcaa1f1c6a53bde79196aa902f1720acdb6d | yes |
| extension | 78 | e4c1a0491d3403b9d2953e4537cde064b73a4847 | 8ba27070119498faaaf81eea0bbe36e68952c68a | yes |
| extension | 79 | 3c3e1114937eb07ecfe5385322c521b85f0f6956 | e4c1a0491d3403b9d2953e4537cde064b73a4847 | yes |
| extension | 80 | b085d8b4cc34499bd3b627ca8ee86cd69f974b9e | 3c3e1114937eb07ecfe5385322c521b85f0f6956 | yes |

## Ineligible candidates (replaced by the next one)

| rank | commit | why |
|---|---|---|

Run past the stop point and not in the set: 3 candidates (ranks 81, 82, 83).

## B1c pair list: dask (frozen)

Walk from 062b249d88e77aed4b3d86da35b2db8d1485278e; history rule; stop: 15 breaking pairs reached at rank 97; candidates examined 98; core 50 pairs; extension 8 breaking pairs; breaking pairs in all 15; ineligible (replaced) 0.

| part | rank | parent | commit | breaking in S |
|---|---|---|---|---|
| core | 0 | 0fa5e18d511c49f1a9cd5f98c675a9f6cd2fc02f | 062b249d88e77aed4b3d86da35b2db8d1485278e | no |
| core | 1 | 67e20237ab4be5cb4bf249cb22151896d62b1549 | 0fa5e18d511c49f1a9cd5f98c675a9f6cd2fc02f | no |
| core | 2 | 8d53292b05535c41b478ec882dd65d485bf1eb38 | 9c41044af1c5421ba019faf6329f43df43c9fc62 | no |
| core | 3 | 6787b280ff75d08fd5741a9ee68ea72130036ba0 | 8d53292b05535c41b478ec882dd65d485bf1eb38 | no |
| core | 4 | 01202abc70d647cde4af76f38a608e28bad06a52 | 6787b280ff75d08fd5741a9ee68ea72130036ba0 | no |
| core | 5 | a23bf0df3b59514c989b0fe01a9d6b5d4b52f3f6 | 01202abc70d647cde4af76f38a608e28bad06a52 | yes |
| core | 6 | d9a9dd7eae338aa3909eeea91400be59323479b7 | a23bf0df3b59514c989b0fe01a9d6b5d4b52f3f6 | no |
| core | 7 | 21b648b8367843916affbb787382e3e9a069eb40 | d9a9dd7eae338aa3909eeea91400be59323479b7 | yes |
| core | 8 | 595968ecb1bd1751beaf571769414adec2b29d17 | 21b648b8367843916affbb787382e3e9a069eb40 | no |
| core | 9 | 5a3dfb42d4d6fd733e5e40d43c112ea687827449 | cebcc04c04051b292df1f54a8bf73ff1f2fc7461 | yes |
| core | 10 | 1221d345e513d1d2381928c0ddf99fe61ec05e39 | 5a3dfb42d4d6fd733e5e40d43c112ea687827449 | yes |
| core | 11 | 4399aef0bfcba1a57d15cce458d6464fb7c0af2b | 1221d345e513d1d2381928c0ddf99fe61ec05e39 | no |
| core | 12 | e0877d0a89622adf3fb68db3d7ec43475a253fd9 | aa36d373093f226f3aa15378d5a1e9745d1dbfc6 | yes |
| core | 13 | 82dc1dc5871b7d2fab7ae332b0cfad3eaba5827b | e0877d0a89622adf3fb68db3d7ec43475a253fd9 | no |
| core | 14 | b2a4a2157ceb39274e0549968053406be801fe4e | 82dc1dc5871b7d2fab7ae332b0cfad3eaba5827b | no |
| core | 15 | 0b526507ab7254f435039536d058c7c5b958ec4b | b2a4a2157ceb39274e0549968053406be801fe4e | yes |
| core | 16 | bd3a7d6973debc080575d8b038b8c37decec2a58 | cc25aff1c7428dcd02221e0a08081f9003e11ad2 | no |
| core | 17 | c85bae2f1f39996e88b2f04e7a1f13d57ed189d9 | bd3a7d6973debc080575d8b038b8c37decec2a58 | yes |
| core | 18 | 9c3146ab0f53837484ce6cbc0401d659ea0de78b | c85bae2f1f39996e88b2f04e7a1f13d57ed189d9 | no |
| core | 19 | df372bdcdac8e7a7ba7416501bec4dff85e2b650 | 9c3146ab0f53837484ce6cbc0401d659ea0de78b | no |
| core | 20 | 9789fc69797309298a7d8d3705741709cb07a5f3 | df372bdcdac8e7a7ba7416501bec4dff85e2b650 | no |
| core | 21 | f20c0f2124fdcc4b8aa2fe6a74a72eefd96593ce | 9789fc69797309298a7d8d3705741709cb07a5f3 | no |
| core | 22 | b88fbbbb22722b24331c5b4ce76f522c069fdd92 | f06988f719091746b5e317d2f63cc200519a7ce7 | no |
| core | 23 | a78141473222e253eefd30ab83685f210d8819cf | b88fbbbb22722b24331c5b4ce76f522c069fdd92 | no |
| core | 24 | 28479a1f73cd165e12eed3cfccc99094563430e2 | a78141473222e253eefd30ab83685f210d8819cf | no |
| core | 25 | 6080ef5ee7a25641b70fb013723ada6f6c51f471 | 28479a1f73cd165e12eed3cfccc99094563430e2 | no |
| core | 26 | 0e1418f02576c81d80c96e9fbed31257345a9e5f | 67219fabb79ab15899090bac57f10cd04d9b25e3 | no |
| core | 27 | 2109bb767fad41f1f4c93055c00dc3cce78d9a73 | 0e1418f02576c81d80c96e9fbed31257345a9e5f | no |
| core | 28 | fe46cee12e47bfd2b501ad87eb613182778742a1 | 2109bb767fad41f1f4c93055c00dc3cce78d9a73 | no |
| core | 29 | 301e386a105e2e1c8bbac7d4af9184447a34a6a9 | fe46cee12e47bfd2b501ad87eb613182778742a1 | no |
| core | 30 | 6038c83c357c442f9e7abdae3904b19f2694c3c5 | 93fe52657de6f5bdcd3932f003d04b47e42c5e7a | no |
| core | 31 | da79dca74b3ecc06c72b64029b6ef0fcc0f0fddc | 6038c83c357c442f9e7abdae3904b19f2694c3c5 | no |
| core | 32 | 7ed3cd178de3f69e0ce468af313c23ff0b85ae7f | 2a56a414884bd992a69ff6d7787541ca4c1620c6 | no |
| core | 33 | 5f61e42324c3a6cd4da17b5d5ebe4663aa4b8783 | 7ed3cd178de3f69e0ce468af313c23ff0b85ae7f | no |
| core | 34 | 940046e9fd9f94c9da7f8ee98c8ab3720e4e8c6a | 5f61e42324c3a6cd4da17b5d5ebe4663aa4b8783 | no |
| core | 35 | b3460d38bf8195df21ea78d51bb92e8a14455dcd | 940046e9fd9f94c9da7f8ee98c8ab3720e4e8c6a | no |
| core | 36 | f1c2b8a16108f7e19f5c68163ff15b6bced6513b | b3460d38bf8195df21ea78d51bb92e8a14455dcd | no |
| core | 37 | 06c1bb72be354a1629f6e958376420101fed4258 | f1c2b8a16108f7e19f5c68163ff15b6bced6513b | no |
| core | 38 | edf9913d5a5aed67101b8bb45974b2b0de0092d6 | 06c1bb72be354a1629f6e958376420101fed4258 | no |
| core | 39 | fc0f42e21f1b94b3260b75d38704d46f81f9d893 | edf9913d5a5aed67101b8bb45974b2b0de0092d6 | no |
| core | 40 | deead515b12be81bb8d86908290d1bc51ad2736c | fc0f42e21f1b94b3260b75d38704d46f81f9d893 | no |
| core | 41 | cf5bd5a575d840f625a0e3f423605d455fd633cf | deead515b12be81bb8d86908290d1bc51ad2736c | no |
| core | 42 | 876ca37c98451d5968f275227f25da337e41afe8 | 0e0b4a43b7a5a77871bd4063ba315f670cbc4e26 | no |
| core | 43 | c72c143c32a5a0a25bc5665a4876434efffe86b2 | 876ca37c98451d5968f275227f25da337e41afe8 | no |
| core | 44 | 019309acc16e3064fe8cccb184bd76c3588b3e9c | fedfff6140219ffc1c20ccb3ebc97a3e56ce586b | no |
| core | 45 | 6b2c08beda5f9e508972ffe40945630c97362fac | 019309acc16e3064fe8cccb184bd76c3588b3e9c | no |
| core | 46 | dad1b91d934b0bfc17c7344d4b55ce8913d9b22d | 032dc5d6f1e1a474d5cdf1d25a8cc471867181ea | no |
| core | 47 | 1110c97d1efa345867eaca7864c2d41e3894d93a | f2b8287cbdfd076e3f588b56da33714c619f8ea3 | no |
| core | 48 | f67825a60a860c67e4ceb84655892b6c4c0e2456 | 1110c97d1efa345867eaca7864c2d41e3894d93a | no |
| core | 49 | 31ed2703b19e35428217086d0fbb6f8c7cec03ac | f67825a60a860c67e4ceb84655892b6c4c0e2456 | no |
| extension | 57 | 388bb0d7fbb0577bfd689dcdda8e78faa21d583f | 5850488bed14d83c88df16ac9a17541f38dd7248 | yes |
| extension | 60 | 0b1e23e61a39ccea55936a7cb32115786f2ea5ac | 430a95113f1448e4df16d1197774d0f986a20057 | yes |
| extension | 61 | cf0efc4151073495b85220d33ed974851134f407 | 0b1e23e61a39ccea55936a7cb32115786f2ea5ac | yes |
| extension | 63 | a77628cbae4fb2af6bae634eeaa064616decf5f5 | 182ef94e1d443708f52b14b63107ea4c6f0e0cd6 | yes |
| extension | 79 | f5bd55900d5cbf8eb775798134fab4a378422ce4 | d8eb38e97db5a83d893b178a2bb8ec7c34bd8f29 | yes |
| extension | 92 | fa537961547699b4960638e96471f8436224cf97 | 2e9e247771a30611eb133d03892135cd72cf4ba4 | yes |
| extension | 94 | 0cc5108844f5a5f795c3f590adf0e0f171ab50dc | 7f97e68ecb94dc2ebae2451341b549e742a5611c | yes |
| extension | 97 | ae3fc2ed2a9d9203e762ff5e58a5d4270656546e | 9ad67823a29950ad0cb5f6decf51656a290d14d1 | yes |

## Ineligible candidates (replaced by the next one)

| rank | commit | why |
|---|---|---|

## B1c pair list: sympy (frozen)

Walk from 4d8872f0cb9b5a32db80a80d98c8c4b9d11e3b37; history rule; stop: 15 breaking pairs reached at rank 55; candidates examined 56; core 50 pairs; extension 2 breaking pairs; breaking pairs in all 15; ineligible (replaced) 0.

| part | rank | parent | commit | breaking in S |
|---|---|---|---|---|
| core | 0 | b836671fe8459e9301c620117b660c6c8ca20264 | 4d8872f0cb9b5a32db80a80d98c8c4b9d11e3b37 | yes |
| core | 1 | ddea9b09a62294b99a63d8ceafa13508efb61c32 | b836671fe8459e9301c620117b660c6c8ca20264 | no |
| core | 2 | 45fd2d7883da63ce20b806a335487777da04926e | ddea9b09a62294b99a63d8ceafa13508efb61c32 | no |
| core | 3 | ba9d0f610617b919c657187aad12bef73866ba3c | 45fd2d7883da63ce20b806a335487777da04926e | no |
| core | 4 | b6091e94af5ce0464472b5639503e3117efe8dee | ba9d0f610617b919c657187aad12bef73866ba3c | no |
| core | 5 | f61377b13528303c12a27d8c8745e56616f029a3 | dc6baa2d9238dc46dcb617c37538a5f2c341d51e | no |
| core | 6 | a193b301550286b45a3c6860b1e4b3edd988edc5 | f61377b13528303c12a27d8c8745e56616f029a3 | yes |
| core | 7 | 3f79a9ca7b567d0a1f175f97de1454a7132492a6 | a193b301550286b45a3c6860b1e4b3edd988edc5 | no |
| core | 8 | 86aab76140f776b72eb65e5a550d21163e0a9c72 | 3f79a9ca7b567d0a1f175f97de1454a7132492a6 | no |
| core | 9 | c545be5ff6375eb7ea4eb69beec75ba18c76786b | 86aab76140f776b72eb65e5a550d21163e0a9c72 | no |
| core | 10 | ec881d4d66c8d218e4147bb0db192545ebd8ac84 | c545be5ff6375eb7ea4eb69beec75ba18c76786b | no |
| core | 11 | 380a4f9942cc434778222cf5247f2d1492e8f0d1 | ec881d4d66c8d218e4147bb0db192545ebd8ac84 | yes |
| core | 12 | dd1fcab3e10b15727db3964b821088105d09018a | 380a4f9942cc434778222cf5247f2d1492e8f0d1 | no |
| core | 13 | 8904bbb8952de5fdc00b6c57bf6f3a4d022a558f | dd1fcab3e10b15727db3964b821088105d09018a | yes |
| core | 14 | 58f201369c919aa2c1eac71fd958b3186c9b3f28 | 8904bbb8952de5fdc00b6c57bf6f3a4d022a558f | no |
| core | 15 | 67d301f244c7813b12d8cc6f379f30de74c7e586 | 58f201369c919aa2c1eac71fd958b3186c9b3f28 | no |
| core | 16 | 5dcc9980141556e663ef81fbbf8fe2e048c28c44 | 67d301f244c7813b12d8cc6f379f30de74c7e586 | yes |
| core | 17 | ee3c38aea07e53d42808dd89f1bf6fe5823ec6b8 | 5dcc9980141556e663ef81fbbf8fe2e048c28c44 | yes |
| core | 18 | 0fd9bdd788ab5f0b1ee1cc9580f6ef11d3153602 | ee3c38aea07e53d42808dd89f1bf6fe5823ec6b8 | no |
| core | 19 | cc300e2d39576163eb17cfb10e6c1f65b1b002ea | 0fd9bdd788ab5f0b1ee1cc9580f6ef11d3153602 | yes |
| core | 20 | 4cac7ed76442ab6f702c83200959d355e28ccc77 | cc300e2d39576163eb17cfb10e6c1f65b1b002ea | yes |
| core | 21 | bccc7ae46fe570a6f882673188869305299c9e05 | 4cac7ed76442ab6f702c83200959d355e28ccc77 | no |
| core | 22 | 54c3a59954bd98cab616800cc6502bf31c9153e8 | bccc7ae46fe570a6f882673188869305299c9e05 | no |
| core | 23 | cc03682e78d386111c570145b88e8cf6d1fe144f | 54c3a59954bd98cab616800cc6502bf31c9153e8 | no |
| core | 24 | b33c71f226ff46d6280ec0386d2f4b67aa9539a7 | cc03682e78d386111c570145b88e8cf6d1fe144f | no |
| core | 25 | 41d8a70371df193a088f463b076e1557a3527921 | b33c71f226ff46d6280ec0386d2f4b67aa9539a7 | no |
| core | 26 | daaf3571d42b67466fc74b687567432b48bad9f0 | 41d8a70371df193a088f463b076e1557a3527921 | yes |
| core | 27 | 930b991f260ddb50c66d8094a091750d742bbecc | 34b70b1a30f67c3ea9bab59a23c0c62a3ef8d9cd | no |
| core | 28 | 28ce606205d2d7544b13b7c74a275fb8a900087c | 930b991f260ddb50c66d8094a091750d742bbecc | no |
| core | 29 | 2ce85934406c08d16d98c68e50c6fad4fcabbde7 | 28ce606205d2d7544b13b7c74a275fb8a900087c | no |
| core | 30 | da18d5e5c56254d65f1b1216e46918e39d50669d | 2ce85934406c08d16d98c68e50c6fad4fcabbde7 | no |
| core | 31 | cb90683380806aede1093988395cce87eee6d355 | a996c650752731a2a6ead4a4116dd097e4d60c40 | no |
| core | 32 | 34c8af191003aca175f8a2ed8d01da9476e308b3 | cb90683380806aede1093988395cce87eee6d355 | no |
| core | 33 | a8eea83ecd1591d5e4db818585304f3f60914c59 | 5851e3f13873ca8a0040038f3d4fc096aa52ae32 | no |
| core | 34 | 21c050bea617a592042be2f50e2c67614bfa4673 | a8eea83ecd1591d5e4db818585304f3f60914c59 | no |
| core | 35 | b5646b90853edbacd6406447efd4a5c302bde16a | 21c050bea617a592042be2f50e2c67614bfa4673 | yes |
| core | 36 | a3a4cef536f3ee02f05d5c47e1491ad7b0ab3f0b | b5646b90853edbacd6406447efd4a5c302bde16a | no |
| core | 37 | 7f0b42c29807be66eb3bc181c818a431f211ffd4 | a3a4cef536f3ee02f05d5c47e1491ad7b0ab3f0b | no |
| core | 38 | b382c9ddae745d6fd9846c4e0f58e6804ea53372 | 7f0b42c29807be66eb3bc181c818a431f211ffd4 | yes |
| core | 39 | 5cd468bca5316216474ef83cc31cd786e8e3ebd5 | b382c9ddae745d6fd9846c4e0f58e6804ea53372 | no |
| core | 40 | 737d2e7b4c891596ef97aea1e2919f7f30337aef | 5cd468bca5316216474ef83cc31cd786e8e3ebd5 | no |
| core | 41 | b5621c34869388d62193ee0fda33483b81a343c3 | 737d2e7b4c891596ef97aea1e2919f7f30337aef | yes |
| core | 42 | 98450c38f9123e3be362644e6cc48d771c0aa58f | dc2edd31052a13eb1f1b8fbf9b0629271334b093 | no |
| core | 43 | f07466ae38d6f7985c4e9eec2c7dfff43fec3cf7 | 98450c38f9123e3be362644e6cc48d771c0aa58f | no |
| core | 44 | 092d4fd6bbe94d239d5b0d7322969e4f2fde4cdf | bc83192924727faf4cd6bd21cec8cde39d0604f2 | yes |
| core | 45 | 90924581c3a2a559493287d315749bd561e55233 | 092d4fd6bbe94d239d5b0d7322969e4f2fde4cdf | no |
| core | 46 | bc72e87df6707c1fb98e3b8a67a6e8691cece608 | 90924581c3a2a559493287d315749bd561e55233 | no |
| core | 47 | fa7ee53392af364a53f062784cf79d0ecad70e86 | bc72e87df6707c1fb98e3b8a67a6e8691cece608 | no |
| core | 48 | 97ea5547dbe9a0078b3f319185ea785229214c46 | fa7ee53392af364a53f062784cf79d0ecad70e86 | no |
| core | 49 | 97e74c1a97d0cf08ef63be24921f5c9e620d3e68 | 83cbd8bd3cd082e17ca5b2e39227e6c87171a87f | no |
| extension | 52 | 3c33a8283cd02e2e012b57435bd6212ed915a0bc | b7d92cef87a0d683302aed14bb2bb6f13fc94d54 | yes |
| extension | 55 | 430a73019b27bd1883110378dd9d31bbca0c140b | 5f88b01afcd7d429ffb6e549f028b34be6b28ba0 | yes |

## Ineligible candidates (replaced by the next one)

| rank | commit | why |
|---|---|---|

