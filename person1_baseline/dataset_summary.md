# UNSW-NB15 dataset summary

We used the prepared UNSW-NB15 CSV files rather than collecting live network traffic. Each row describes one network connection using features such as protocol, service, state, duration, packets, and byte counts. The dataset provides a binary label: 0 means normal traffic and 1 means an attack.

## Data checked

| Split | Total records | Normal | Attack |
| --- | ---: | ---: | ---: |
| Training | 175,341 | 56,000 | 119,341 |
| Testing | 82,332 | 37,000 | 45,332 |

- Raw training columns: **45**
- Input features after removing `id`, `label`, and `attack_cat`: **42**
- Columns with the most missing values: No blank values were detected by pandas in the training CSV.
- Attack categories present in labeled attack records: Generic (40,000), Exploits (33,393), Fuzzers (18,184), DoS (12,264), Reconnaissance (10,491), Analysis (2,000), Backdoor (1,746), Shellcode (1,133), Worms (130)

We kept the provided training and testing split so the models could be compared on the same test records. Results from this controlled historical dataset do not establish how a model would perform on live traffic.
