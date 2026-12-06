# CUSTOMER / BP
Candidate catalog only; confirm release, field ownership, keys and project mandatory rules. Related objects are not necessarily screen views. No system verification.

| View | Tables | Candidate grain | Candidate fields |
|---|---|---|---|
| General BP | BUT000 | PARTNER | TYPE,BU_GROUP,NAME_ORG1 |
| BP roles | BUT100 | PARTNER,RLTYP | RLTYP |
| Address | BUT020,ADRC | PARTNER,ADDRNUMBER | COUNTRY,CITY1,POST_CODE1,STREET |
| Bank details | BUT0BK | PARTNER,BKVID | BANKS,BANKL,BANKN |
| Tax numbers | DFKKBPTAXNUM | PARTNER,TAXTYPE | TAXNUM |
