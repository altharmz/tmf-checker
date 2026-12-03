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
| `TMF622-ProductOrder-v4.0.0.swagger.json` | TMF622 Product Ordering | 4.0.0 | [TMF622_ProductOrder](https://github.com/tmforum-apis/TMF622_ProductOrder/blob/a3825f95248eb04fb1c7e2321305bc99631168a4/TMF622-ProductOrder-v4.0.0.swagger.json) |
| `TMF622-ProductOrdering-v5.0.0.oas.yaml` | TMF622 Product Ordering | 5.0.0 | [TMF622_ProductOrder](https://github.com/tmforum-apis/TMF622_ProductOrder/blob/a3825f95248eb04fb1c7e2321305bc99631168a4/TMF622-ProductOrdering-v5.0.0.oas.yaml) |
| `TMF629-Customer-v4.0.0.swagger.json` | TMF629 Customer | 4.0.0 | [TMF629_CustomerManagement](https://github.com/tmforum-apis/TMF629_CustomerManagement/blob/f60fa840989b88d27fdd0a397c7923f19c9d8168/TMF629-Customer-v4.0.0.swagger.json) |
| `TMF629-Customer_Management-v5.0.1.oas.yaml` | TMF629 Customer | 5.0.1 | [TMF629_CustomerManagement](https://github.com/tmforum-apis/TMF629_CustomerManagement/blob/f60fa840989b88d27fdd0a397c7923f19c9d8168/TMF629-Customer_Management-v5.0.1.oas.yaml) |
| `TMF632-Party-v4.0.0.swagger.json` | TMF632 Party | 4.0.0 | [TMF632_PartyManagement](https://github.com/tmforum-apis/TMF632_PartyManagement/blob/11c6a0ecf2b9a7007f43e86601b37e45d9f39b1e/TMF632-Party-v4.0.0.swagger.json) |
| `TMF632-Party_Management-v5.0.0.oas.yaml` | TMF632 Party | 5.0.0 | [TMF632_PartyManagement](https://github.com/tmforum-apis/TMF632_PartyManagement/blob/11c6a0ecf2b9a7007f43e86601b37e45d9f39b1e/TMF632-Party_Management-v5.0.0.oas.yaml) |
| `TMF633-ServiceCatalog-v4.0.0.swagger.json` | TMF633 Service Catalog | 4.0.0 | [TMF633_ServiceCatalog](https://github.com/tmforum-apis/TMF633_ServiceCatalog/blob/59fd9d082059df75652ca4be408d6a702487a571/TMF633-ServiceCatalog-v4.0.0.swagger.json) |
| `TMF637-ProductInventory-v4.0.0.swagger.json` | TMF637 Product Inventory | 4.0.0 | [TMF637_ProductInventory](https://github.com/tmforum-apis/TMF637_ProductInventory/blob/f598b4a02186071f2794b8f9b4f6904ef0a8aa52/TMF637-ProductInventory-v4.0.0.swagger.json) |
| `TMF637-ProductInventory-v5.0.0.oas.yaml` | TMF637 Product Inventory | 5.0.0 | [TMF637_ProductInventory](https://github.com/tmforum-apis/TMF637_ProductInventory/blob/f598b4a02186071f2794b8f9b4f6904ef0a8aa52/TMF637-ProductInventory-v5.0.0.oas.yaml) |
| `TMF638-ServiceInventory-v4.0.0.swagger.json` | TMF638 Service Inventory | 4.0.0 | [TMF638_ServiceInventory](https://github.com/tmforum-apis/TMF638_ServiceInventory/blob/50fc82942e423c81896362d1ab9847f7c918cf7f/TMF638-ServiceInventory-v4.0.0.swagger.json) |
| `TMF638-Service_Inventory_Management-v5.0.0.oas.yaml` | TMF638 Service Inventory | 5.0.0 | [TMF638_ServiceInventory](https://github.com/tmforum-apis/TMF638_ServiceInventory/blob/50fc82942e423c81896362d1ab9847f7c918cf7f/TMF638-Service_Inventory_Management-v5.0.0.oas.yaml) |
| `TMF639_Resource_Inventory_Management_API_v4.0.0_swagger.json` | TMF639 Resource Inventory | 4.0.0 | [TMF639_ResourceInventory](https://github.com/tmforum-apis/TMF639_ResourceInventory/blob/2693a854940de3c6e15b1aade24f981d94b75d3a/TMF639_Resource_Inventory_Management_API_v4.0.0_swagger.json) |
| `TMF639-Resource_Inventory_Management-v5.0.0.oas.yaml` | TMF639 Resource Inventory | 5.0.0 | [TMF639_ResourceInventory](https://github.com/tmforum-apis/TMF639_ResourceInventory/blob/2693a854940de3c6e15b1aade24f981d94b75d3a/TMF639-Resource_Inventory_Management-v5.0.0.oas.yaml) |
| `TMF641-ServiceOrdering-v4.1.0.swagger.json` | TMF641 Service Ordering | 4.1.0 | [TMF641_ServiceOrder](https://github.com/tmforum-apis/TMF641_ServiceOrder/blob/b366ee4ffcdcb57cda6b184a8a8d0eac18bd5704/TMF641-ServiceOrdering-v4.1.0.swagger.json) |
| `TMF666-Account-v4.0.0.swagger.json` | TMF666 Account | 4.0.0 | [TMF666_AccountManagement](https://github.com/tmforum-apis/TMF666_AccountManagement/blob/8b9c4f62cbf8c41f5b71f5836f48486a3fd856b8/TMF666-Account-v4.0.0.swagger.json) |
| `TMF666-Account_Management-v5.0.0.oas.yaml` | TMF666 Account | 5.0.0 | [TMF666_AccountManagement](https://github.com/tmforum-apis/TMF666_AccountManagement/blob/8b9c4f62cbf8c41f5b71f5836f48486a3fd856b8/TMF666-Account_Management-v5.0.0.oas.yaml) |
| `TMF669-PartyRole-v4.0.0.swagger.json` | TMF669 Party Role | 4.0.0 | [TMF669_PartyRole](https://github.com/tmforum-apis/TMF669_PartyRole/blob/c55514aa2c28b5f63e328395b747457148800f99/TMF669-PartyRole-v4.0.0.swagger.json) |
| `TMF669-Party_Role_Management-v5.0.0.oas.yaml` | TMF669 Party Role | 5.0.0 | [TMF669_PartyRole](https://github.com/tmforum-apis/TMF669_PartyRole/blob/c55514aa2c28b5f63e328395b747457148800f99/TMF669-Party_Role_Management-v5.0.0.oas.yaml) |
| `TMF678-CustomerBill-v4.0.0.swagger.json` | TMF678 Customer Bill | 4.0.0 | [TMF678_CustomerBill](https://github.com/tmforum-apis/TMF678_CustomerBill/blob/6d1628e7ac15f077083216f9bccd469e9f1af74f/TMF678-CustomerBill-v4.0.0.swagger.json) |
| `TMF678-CustomerBill-v5.0.0.oas.yaml` | TMF678 Customer Bill | 5.0.0 | [TMF678_CustomerBill](https://github.com/tmforum-apis/TMF678_CustomerBill/blob/6d1628e7ac15f077083216f9bccd469e9f1af74f/TMF678-CustomerBill-v5.0.0.oas.yaml) |

## Upstream blob SHAs

| File | Upstream blob SHA |
|------|-------------------|
| `TMF620-ProductCatalog-v4.1.0.swagger.json` | `5cb659a9933914a1c420036481b1138984022eec` |
| `TMF620-Product_Catalog_Management-v5.0.0.oas.yaml` | `545dedbca967b0949e2df054268ada76e44fd564` |
| `TMF622-ProductOrder-v4.0.0.swagger.json` | `2be7de5c517b4805f80da4746828bbaf71f8c488` |
| `TMF622-ProductOrdering-v5.0.0.oas.yaml` | `64a933b31d8ad9ce433e174dee330e491319b2e9` |
| `TMF629-Customer-v4.0.0.swagger.json` | `cf14a8c58f1267d401fc19dabcad2d8d2c7fd56c` |
| `TMF629-Customer_Management-v5.0.1.oas.yaml` | `467d54a24c6f85541980daf82fbdead6ad57868e` |
| `TMF632-Party-v4.0.0.swagger.json` | `d8f75215ae7fccb25fe66d967847acbb6b7a37e6` |
| `TMF632-Party_Management-v5.0.0.oas.yaml` | `72ae9fdab3f19beadb995f24dccf84e1b62fb784` |
| `TMF633-ServiceCatalog-v4.0.0.swagger.json` | `2c13072b205a9a1aa00bcbaf88a5fd1924528f69` |
| `TMF637-ProductInventory-v4.0.0.swagger.json` | `74d37b15f31f5003a740bc0dc142f540ac6f9ca3` |
| `TMF637-ProductInventory-v5.0.0.oas.yaml` | `637ee2e7e156adf8e640102d9bd951d229ab24e9` |
| `TMF638-ServiceInventory-v4.0.0.swagger.json` | `2e26fce9e3737cdce71647057c7d2df4cd0a5870` |
| `TMF638-Service_Inventory_Management-v5.0.0.oas.yaml` | `f51a857aefd3426319a16b70b9be671924b62954` |
| `TMF639_Resource_Inventory_Management_API_v4.0.0_swagger.json` | `42bf3224c71bf3327a2e295f4ba763242cbc286c` |
| `TMF639-Resource_Inventory_Management-v5.0.0.oas.yaml` | `2c34d9772bb937e4aebb59ae71d1a6825df39737` |
| `TMF641-ServiceOrdering-v4.1.0.swagger.json` | `051283f26ee49e921c098441e2ed2179597b3fa2` |
| `TMF666-Account-v4.0.0.swagger.json` | `e3cef173bbf5ea98c6819d5531a53f9fd22972b0` |
| `TMF666-Account_Management-v5.0.0.oas.yaml` | `082fb3d09777b8c894283f9c6649c5daa690660f` |
| `TMF669-PartyRole-v4.0.0.swagger.json` | `09bd600992fc3c586f9158741f2672cc787d8080` |
| `TMF669-Party_Role_Management-v5.0.0.oas.yaml` | `d059ca0d0c8fac645b9a0585d947d67db6d60b0b` |
| `TMF678-CustomerBill-v4.0.0.swagger.json` | `ba9f33807ad9951332404cccdc85835c5dfa31a2` |
| `TMF678-CustomerBill-v5.0.0.oas.yaml` | `9425d310fda1e739b21595d2b445b7bc6ca6d5cb` |
