# Bundled TM Forum Open API specifications

Unmodified copies of the official TM Forum Open API definitions, from the
[tmforum-apis](https://github.com/tmforum-apis) GitHub organization. Each file is pinned to
an upstream commit and licensed under the **Apache License 2.0** (see each source
repository's `LICENSE` and this project's `NOTICE`).

Three checks prove different things:

- **README vs upstream:** `make specs-verify` (`scripts/verify_specs_upstream.py`) fetches
  each file's git blob SHA from the GitHub API at the pinned commit and compares it with the
  table below. It needs the network, so it is not part of `make test`.
- **Files vs README:** `tests/test_spec_provenance.py` recomputes each local file's blob SHA
  offline and compares it with the table.
- **Later tampering:** `sha256sum -c SHA256SUMS` (run in this folder).

To add or update a file: download it at a pinned commit, add its rows to both tables and to
`BUNDLED` in `src/tmf_checker/spec.py`, regenerate `SHA256SUMS`, and run `make specs-verify`.

## Sources

| File | API | Version | Source |
|------|-----|---------|--------|
| `TMF620-ProductCatalog-v4.1.0.swagger.json` | TMF620 Product Catalog | 4.1.0 | [TMF620_ProductCatalog](https://github.com/tmforum-apis/TMF620_ProductCatalog/blob/24e69f3026f2b514baa27d7206540fc7b55bcb45/TMF620-ProductCatalog-v4.1.0.swagger.json) |
| `TMF620-Product_Catalog_Management-v5.0.0.oas.yaml` | TMF620 Product Catalog | 5.0.0 | [TMF620_ProductCatalog](https://github.com/tmforum-apis/TMF620_ProductCatalog/blob/24e69f3026f2b514baa27d7206540fc7b55bcb45/TMF620-Product_Catalog_Management-v5.0.0.oas.yaml) |
| `TMF621-TroubleTicket-v4.0.0.swagger.json` | TMF621 Trouble Ticket | 4.0.0 | [TMF621_TroubleTicket](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/cd24d2357e28501b4ab0def951150639443c0058/TMF621-TroubleTicket-v4.0.0.swagger.json) |
| `TMF621-Trouble_Ticket-v5.0.1.oas.yaml` | TMF621 Trouble Ticket | 5.0.1 | [TMF621_TroubleTicket](https://github.com/tmforum-apis/TMF621_TroubleTicket/blob/cd24d2357e28501b4ab0def951150639443c0058/TMF621-Trouble_Ticket-v5.0.1.oas.yaml) |
| `TMF622-ProductOrder-v4.0.0.swagger.json` | TMF622 Product Ordering | 4.0.0 | [TMF622_ProductOrder](https://github.com/tmforum-apis/TMF622_ProductOrder/blob/a3825f95248eb04fb1c7e2321305bc99631168a4/TMF622-ProductOrder-v4.0.0.swagger.json) |
| `TMF622-ProductOrdering-v5.0.0.oas.yaml` | TMF622 Product Ordering | 5.0.0 | [TMF622_ProductOrder](https://github.com/tmforum-apis/TMF622_ProductOrder/blob/a3825f95248eb04fb1c7e2321305bc99631168a4/TMF622-ProductOrdering-v5.0.0.oas.yaml) |
| `TMF629-Customer-v4.0.0.swagger.json` | TMF629 Customer | 4.0.0 | [TMF629_CustomerManagement](https://github.com/tmforum-apis/TMF629_CustomerManagement/blob/f60fa840989b88d27fdd0a397c7923f19c9d8168/TMF629-Customer-v4.0.0.swagger.json) |
| `TMF629-Customer_Management-v5.0.1.oas.yaml` | TMF629 Customer | 5.0.1 | [TMF629_CustomerManagement](https://github.com/tmforum-apis/TMF629_CustomerManagement/blob/f60fa840989b88d27fdd0a397c7923f19c9d8168/TMF629-Customer_Management-v5.0.1.oas.yaml) |
| `TMF632-Party-v4.0.0.swagger.json` | TMF632 Party | 4.0.0 | [TMF632_PartyManagement](https://github.com/tmforum-apis/TMF632_PartyManagement/blob/11c6a0ecf2b9a7007f43e86601b37e45d9f39b1e/TMF632-Party-v4.0.0.swagger.json) |
| `TMF632-Party_Management-v5.0.0.oas.yaml` | TMF632 Party | 5.0.0 | [TMF632_PartyManagement](https://github.com/tmforum-apis/TMF632_PartyManagement/blob/11c6a0ecf2b9a7007f43e86601b37e45d9f39b1e/TMF632-Party_Management-v5.0.0.oas.yaml) |
| `TMF633-ServiceCatalog-v4.0.0.swagger.json` | TMF633 Service Catalog | 4.0.0 | [TMF633_ServiceCatalog](https://github.com/tmforum-apis/TMF633_ServiceCatalog/blob/59fd9d082059df75652ca4be408d6a702487a571/TMF633-ServiceCatalog-v4.0.0.swagger.json) |
| `TMF635-UsageManagement-v4.0.0.swagger.json` | TMF635 Usage | 4.0.0 | [TMF635_UsageManagement](https://github.com/tmforum-apis/TMF635_UsageManagement/blob/82ea3c6415351b1725b4fd94bcd80ca08425425f/TMF635-UsageManagement-v4.0.0.swagger.json) |
| `TMF635-Product_Usage_Management-v5.0.0.oas.yaml` | TMF635 Usage | 5.0.0 | [TMF635_UsageManagement](https://github.com/tmforum-apis/TMF635_UsageManagement/blob/82ea3c6415351b1725b4fd94bcd80ca08425425f/TMF635-Product_Usage_Management-v5.0.0.oas.yaml) |
| `TMF637-ProductInventory-v4.0.0.swagger.json` | TMF637 Product Inventory | 4.0.0 | [TMF637_ProductInventory](https://github.com/tmforum-apis/TMF637_ProductInventory/blob/f598b4a02186071f2794b8f9b4f6904ef0a8aa52/TMF637-ProductInventory-v4.0.0.swagger.json) |
| `TMF637-ProductInventory-v5.0.0.oas.yaml` | TMF637 Product Inventory | 5.0.0 | [TMF637_ProductInventory](https://github.com/tmforum-apis/TMF637_ProductInventory/blob/f598b4a02186071f2794b8f9b4f6904ef0a8aa52/TMF637-ProductInventory-v5.0.0.oas.yaml) |
| `TMF638-ServiceInventory-v4.0.0.swagger.json` | TMF638 Service Inventory | 4.0.0 | [TMF638_ServiceInventory](https://github.com/tmforum-apis/TMF638_ServiceInventory/blob/50fc82942e423c81896362d1ab9847f7c918cf7f/TMF638-ServiceInventory-v4.0.0.swagger.json) |
| `TMF638-Service_Inventory_Management-v5.0.0.oas.yaml` | TMF638 Service Inventory | 5.0.0 | [TMF638_ServiceInventory](https://github.com/tmforum-apis/TMF638_ServiceInventory/blob/50fc82942e423c81896362d1ab9847f7c918cf7f/TMF638-Service_Inventory_Management-v5.0.0.oas.yaml) |
| `TMF639_Resource_Inventory_Management_API_v4.0.0_swagger.json` | TMF639 Resource Inventory | 4.0.0 | [TMF639_ResourceInventory](https://github.com/tmforum-apis/TMF639_ResourceInventory/blob/2693a854940de3c6e15b1aade24f981d94b75d3a/TMF639_Resource_Inventory_Management_API_v4.0.0_swagger.json) |
| `TMF639-Resource_Inventory_Management-v5.0.0.oas.yaml` | TMF639 Resource Inventory | 5.0.0 | [TMF639_ResourceInventory](https://github.com/tmforum-apis/TMF639_ResourceInventory/blob/2693a854940de3c6e15b1aade24f981d94b75d3a/TMF639-Resource_Inventory_Management-v5.0.0.oas.yaml) |
| `TMF641-ServiceOrdering-v4.1.0.swagger.json` | TMF641 Service Ordering | 4.1.0 | [TMF641_ServiceOrder](https://github.com/tmforum-apis/TMF641_ServiceOrder/blob/b366ee4ffcdcb57cda6b184a8a8d0eac18bd5704/TMF641-ServiceOrdering-v4.1.0.swagger.json) |
| `TMF644-Privacy-v4.0.0.swagger.json` | TMF644 Privacy | 4.0.0 | [TMF644_Privacy](https://github.com/tmforum-apis/TMF644_Privacy/blob/8f98f7e9ed5aea3111f0faf21358a114e747964f/TMF644-Privacy-v4.0.0.swagger.json) |
| `TMF644-Privacy-v5.0.0.oas.yaml` | TMF644 Privacy | 5.0.0 | [TMF644_Privacy](https://github.com/tmforum-apis/TMF644_Privacy/blob/8f98f7e9ed5aea3111f0faf21358a114e747964f/TMF644-Privacy-v5.0.0.oas.yaml) |
| `TMF654-PrepayBalance-v4.0.0.swagger.json` | TMF654 Prepay Balance | 4.0.0 | [TMF654_PrepayBalanceManagement](https://github.com/tmforum-apis/TMF654_PrepayBalanceManagement/blob/562e655d14d796b8380b4e244a5b601f69d60b64/TMF654-PrepayBalance-v4.0.0.swagger.json) |
| `TMF666-Account-v4.0.0.swagger.json` | TMF666 Account | 4.0.0 | [TMF666_AccountManagement](https://github.com/tmforum-apis/TMF666_AccountManagement/blob/8b9c4f62cbf8c41f5b71f5836f48486a3fd856b8/TMF666-Account-v4.0.0.swagger.json) |
| `TMF666-Account_Management-v5.0.0.oas.yaml` | TMF666 Account | 5.0.0 | [TMF666_AccountManagement](https://github.com/tmforum-apis/TMF666_AccountManagement/blob/8b9c4f62cbf8c41f5b71f5836f48486a3fd856b8/TMF666-Account_Management-v5.0.0.oas.yaml) |
| `TMF667-Document-v4.0.0.swagger.json` | TMF667 Document | 4.0.0 | [TMF667_Document](https://github.com/tmforum-apis/TMF667_Document/blob/28acc196bb488281b215cc9bb4752d90233d0719/TMF667-Document-v4.0.0.swagger.json) |
| `TMF667-Document_Management-v5.0.0.oas.yaml` | TMF667 Document | 5.0.0 | [TMF667_Document](https://github.com/tmforum-apis/TMF667_Document/blob/28acc196bb488281b215cc9bb4752d90233d0719/TMF667-Document_Management-v5.0.0.oas.yaml) |
| `TMF669-PartyRole-v4.0.0.swagger.json` | TMF669 Party Role | 4.0.0 | [TMF669_PartyRole](https://github.com/tmforum-apis/TMF669_PartyRole/blob/c55514aa2c28b5f63e328395b747457148800f99/TMF669-PartyRole-v4.0.0.swagger.json) |
| `TMF669-Party_Role_Management-v5.0.0.oas.yaml` | TMF669 Party Role | 5.0.0 | [TMF669_PartyRole](https://github.com/tmforum-apis/TMF669_PartyRole/blob/c55514aa2c28b5f63e328395b747457148800f99/TMF669-Party_Role_Management-v5.0.0.oas.yaml) |
| `TMF670-PaymentMethod-v4.0.0.swagger.json` | TMF670 Payment Method | 4.0.0 | [TMF670_PaymentMethods](https://github.com/tmforum-apis/TMF670_PaymentMethods/blob/dc8dfeb39382736cb40e79704ee6ba25a588dc3b/TMF670-PaymentMethod-v4.0.0.swagger.json) |
| `TMF676-Payment-v4.0.0.swagger.json` | TMF676 Payment | 4.0.0 | [TMF676_PaymentManagement](https://github.com/tmforum-apis/TMF676_PaymentManagement/blob/1de83fd2dc6d09e250c9d1ca7abf3b1b93688d9f/TMF676-Payment-v4.0.0.swagger.json) |
| `TMF677-UsageConsumption-v4.0.0.swagger.json` | TMF677 Usage Consumption | 4.0.0 | [TMF677_UsageConsumption](https://github.com/tmforum-apis/TMF677_UsageConsumption/blob/16b10533fab5329a711032f0acd6901d1e827c10/TMF677-UsageConsumption-v4.0.0.swagger.json) |
| `TMF677-Usage_Consumption-v5.0.0.oas.yaml` | TMF677 Usage Consumption | 5.0.0 | [TMF677_UsageConsumption](https://github.com/tmforum-apis/TMF677_UsageConsumption/blob/16b10533fab5329a711032f0acd6901d1e827c10/TMF677-Usage_Consumption-v5.0.0.oas.yaml) |
| `TMF678-CustomerBill-v4.0.0.swagger.json` | TMF678 Customer Bill | 4.0.0 | [TMF678_CustomerBill](https://github.com/tmforum-apis/TMF678_CustomerBill/blob/6d1628e7ac15f077083216f9bccd469e9f1af74f/TMF678-CustomerBill-v4.0.0.swagger.json) |
| `TMF678-CustomerBill-v5.0.0.oas.yaml` | TMF678 Customer Bill | 5.0.0 | [TMF678_CustomerBill](https://github.com/tmforum-apis/TMF678_CustomerBill/blob/6d1628e7ac15f077083216f9bccd469e9f1af74f/TMF678-CustomerBill-v5.0.0.oas.yaml) |
| `TMF679-ProductOfferingQualification-v4.0.0.swagger.json` | TMF679 Product Offering Qualification | 4.0.0 | [TMF679_ProductOfferingQualification](https://github.com/tmforum-apis/TMF679_ProductOfferingQualification/blob/8ab73abb50c5edd3a1ccdd0dc8cd16f0d33032af/TMF679-ProductOfferingQualification-v4.0.0.swagger.json) |
| `TMF679-Product_Offering_Qualification-v5.0.0.oas.yaml` | TMF679 Product Offering Qualification | 5.0.0 | [TMF679_ProductOfferingQualification](https://github.com/tmforum-apis/TMF679_ProductOfferingQualification/blob/8ab73abb50c5edd3a1ccdd0dc8cd16f0d33032af/TMF679-Product_Offering_Qualification-v5.0.0.oas.yaml) |
| `TMF681-Communication-v4.0.0.swagger.json` | TMF681 Communication | 4.0.0 | [TMF681_Communication](https://github.com/tmforum-apis/TMF681_Communication/blob/057a390f6c20ec3176a66aec0573c44b7f70711e/TMF681-Communication-v4.0.0.swagger.json) |
| `TMF683-PartyInteraction-v4.0.0.swagger.json` | TMF683 Party Interaction | 4.0.0 | [TMF683_PartyInteraction](https://github.com/tmforum-apis/TMF683_PartyInteraction/blob/500f0cc099188e89e50a062b1c38d1af25e171bb/TMF683-PartyInteraction-v4.0.0.swagger.json) |
| `TMF683-Party_Interaction-v5.0.0.oas.yaml` | TMF683 Party Interaction | 5.0.0 | [TMF683_PartyInteraction](https://github.com/tmforum-apis/TMF683_PartyInteraction/blob/500f0cc099188e89e50a062b1c38d1af25e171bb/TMF683-Party_Interaction-v5.0.0.oas.yaml) |

## Upstream blob SHAs

| File | Upstream blob SHA |
|------|-------------------|
| `TMF620-ProductCatalog-v4.1.0.swagger.json` | `5cb659a9933914a1c420036481b1138984022eec` |
| `TMF620-Product_Catalog_Management-v5.0.0.oas.yaml` | `545dedbca967b0949e2df054268ada76e44fd564` |
| `TMF621-TroubleTicket-v4.0.0.swagger.json` | `c5636ba516da0af44049c39f18c4f3b75ce04d1c` |
| `TMF621-Trouble_Ticket-v5.0.1.oas.yaml` | `645fe4149ab97ba08fd21ad598007727005674d4` |
| `TMF622-ProductOrder-v4.0.0.swagger.json` | `2be7de5c517b4805f80da4746828bbaf71f8c488` |
| `TMF622-ProductOrdering-v5.0.0.oas.yaml` | `64a933b31d8ad9ce433e174dee330e491319b2e9` |
| `TMF629-Customer-v4.0.0.swagger.json` | `cf14a8c58f1267d401fc19dabcad2d8d2c7fd56c` |
| `TMF629-Customer_Management-v5.0.1.oas.yaml` | `467d54a24c6f85541980daf82fbdead6ad57868e` |
| `TMF632-Party-v4.0.0.swagger.json` | `d8f75215ae7fccb25fe66d967847acbb6b7a37e6` |
| `TMF632-Party_Management-v5.0.0.oas.yaml` | `72ae9fdab3f19beadb995f24dccf84e1b62fb784` |
| `TMF633-ServiceCatalog-v4.0.0.swagger.json` | `2c13072b205a9a1aa00bcbaf88a5fd1924528f69` |
| `TMF635-UsageManagement-v4.0.0.swagger.json` | `a463e16dd5b1e83b8ac7c50e628bd762cb4f73f9` |
| `TMF635-Product_Usage_Management-v5.0.0.oas.yaml` | `6186bd90b5c9f2dcf2199a2f21fcf2a3a7aee71f` |
| `TMF637-ProductInventory-v4.0.0.swagger.json` | `74d37b15f31f5003a740bc0dc142f540ac6f9ca3` |
| `TMF637-ProductInventory-v5.0.0.oas.yaml` | `637ee2e7e156adf8e640102d9bd951d229ab24e9` |
| `TMF638-ServiceInventory-v4.0.0.swagger.json` | `2e26fce9e3737cdce71647057c7d2df4cd0a5870` |
| `TMF638-Service_Inventory_Management-v5.0.0.oas.yaml` | `f51a857aefd3426319a16b70b9be671924b62954` |
| `TMF639_Resource_Inventory_Management_API_v4.0.0_swagger.json` | `42bf3224c71bf3327a2e295f4ba763242cbc286c` |
| `TMF639-Resource_Inventory_Management-v5.0.0.oas.yaml` | `2c34d9772bb937e4aebb59ae71d1a6825df39737` |
| `TMF641-ServiceOrdering-v4.1.0.swagger.json` | `051283f26ee49e921c098441e2ed2179597b3fa2` |
| `TMF644-Privacy-v4.0.0.swagger.json` | `18f272532968b52a2e1c00a674f55510a423d51e` |
| `TMF644-Privacy-v5.0.0.oas.yaml` | `f7deaf957843f1f01d1fc18945ecee9983477ac6` |
| `TMF654-PrepayBalance-v4.0.0.swagger.json` | `60378955ca383e0f2e6427d57d9d9d5ed1ddb349` |
| `TMF666-Account-v4.0.0.swagger.json` | `e3cef173bbf5ea98c6819d5531a53f9fd22972b0` |
| `TMF666-Account_Management-v5.0.0.oas.yaml` | `082fb3d09777b8c894283f9c6649c5daa690660f` |
| `TMF667-Document-v4.0.0.swagger.json` | `d9d1a7fbf66020929f0ededd877aa8b8377b6a9c` |
| `TMF667-Document_Management-v5.0.0.oas.yaml` | `67ed0d52301f1a286df5eeb6d97b86c54252dbbf` |
| `TMF669-PartyRole-v4.0.0.swagger.json` | `09bd600992fc3c586f9158741f2672cc787d8080` |
| `TMF669-Party_Role_Management-v5.0.0.oas.yaml` | `d059ca0d0c8fac645b9a0585d947d67db6d60b0b` |
| `TMF670-PaymentMethod-v4.0.0.swagger.json` | `02ac9876a575d7da56afa30ce31c58e0c952c5ae` |
| `TMF676-Payment-v4.0.0.swagger.json` | `b3fcf10ad03954ddd2619df48bb6907ac96390f7` |
| `TMF677-UsageConsumption-v4.0.0.swagger.json` | `2cfe65859e11fc9913b51e6a3d2b47c74e7b19f9` |
| `TMF677-Usage_Consumption-v5.0.0.oas.yaml` | `955ac614610ba473814af6297cda403265deac50` |
| `TMF678-CustomerBill-v4.0.0.swagger.json` | `ba9f33807ad9951332404cccdc85835c5dfa31a2` |
| `TMF678-CustomerBill-v5.0.0.oas.yaml` | `9425d310fda1e739b21595d2b445b7bc6ca6d5cb` |
| `TMF679-ProductOfferingQualification-v4.0.0.swagger.json` | `e47b5ba4ce6cd3be63f80db634c6b246878017fc` |
| `TMF679-Product_Offering_Qualification-v5.0.0.oas.yaml` | `06a09c7541e1b26cb6a19b1f63e7fa593364d963` |
| `TMF681-Communication-v4.0.0.swagger.json` | `16f56e0ce2476cc5e3f756d5b9b98d11bb26a0af` |
| `TMF683-PartyInteraction-v4.0.0.swagger.json` | `34a6d829d5bd44e43837d36f4543f3d7f7029804` |
| `TMF683-Party_Interaction-v5.0.0.oas.yaml` | `ad22459677788e089e2f5615c5c452a60d98a349` |
