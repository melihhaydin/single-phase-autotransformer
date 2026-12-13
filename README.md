# Single-Phase Autotransformer Analyzer

Design experiment for **EEE 3003 Electromechanical Energy Conversion**, Mugla Sitki Kocman University.

A 25 kVA, 2400/240 V transformer is reconnected as a 2400/2640 V step-up autotransformer
(275 kVA) to compensate a 240 V feeder voltage drop. The program compares both connections.

![Program window](screenshot.png)

## Features
- Rated currents and power of the autotransformer connection
- Equivalent circuit from open-circuit and short-circuit test data
- Efficiency, all-day efficiency and voltage regulation
- Interactive window: load, power factor, lagging/leading
- Warnings for overload and light-load overvoltage

## How to run
```
pip install -r requirements.txt
python autotransformer.py             # results + interactive window
python autotransformer.py --figures   # results + plots saved in figures/
```

## Main results (full load)
| Quantity | Two-winding | Autotransformer |
|---|---|---|
| Rating | 25 kVA | 275 kVA |
| Efficiency (pf 1) | 97.89 % | 99.80 % |
| Voltage regulation (pf 0.8 lagging) | 2.244 % | 0.204 % |
| All-day efficiency | 96.89 % | 99.71 % |

## Test data
Published values from King Fahd University of Petroleum & Minerals, EE 306, Homework III
([link](https://faculty.kfupm.edu.sa/EE/ibrahimh/161/HW3-QUESTIONS-161.pdf)).
They were measured at 60 Hz; this study assumes the same values for a 50 Hz unit.

## Authors
- 230702016 Mehmet Cihan GÜNEŞ
- 230702019 Melih AYDIN

Video: https://youtu.be/6s_D_Un88Vc
