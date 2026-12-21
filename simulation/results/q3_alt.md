# sim_q3_alt.py results

## 1. Lowest 24Vbus U4 can force (U4A output at its ceiling), 12 ohm, +24V = 24 V and 21.6 V
Needed: well under 12 V (idle) for any audio, ~2 V for full volume.

| Q3 | U4 | 25 C, 24 V | hot, 24 V | hot, 21.6 V |
|---|---|---|---|---|
| IRF9540N min Vth | TL072 typical | 0.0 V | 0.0 V | 0.0 V |
| IRF9540N min Vth | TL072 weakest | 23.4 V | 23.6 V | 21.2 V |
| IRF9540N min Vth | OPA2171 (RRO) | 0.0 V | 0.0 V | 0.0 V |
| IRF9540N max Vth | TL072 typical | 0.0 V | 0.0 V | 0.0 V |
| IRF9540N max Vth | TL072 weakest | 0.0 V | 0.0 V | 0.0 V |
| IRF9540N max Vth | OPA2171 (RRO) | 0.0 V | 0.0 V | 0.0 V |
| IRF9540N sorted >= 3.2 V | TL072 typical | 0.0 V | 0.0 V | 0.0 V |
| IRF9540N sorted >= 3.2 V | TL072 weakest | 0.0 V | 1.6 V | 1.6 V |
| IRF9540N sorted >= 3.2 V | OPA2171 (RRO) | 0.0 V | 0.0 V | 0.0 V |
| IXTP24P085T min Vth | TL072 typical | 0.0 V | 0.0 V | 0.0 V |
| IXTP24P085T min Vth | TL072 weakest | 12.7 V | 23.6 V | 21.3 V |
| IXTP24P085T min Vth | OPA2171 (RRO) | 0.0 V | 0.0 V | 0.0 V |
| IXTP24P085T max Vth | TL072 typical | 0.0 V | 0.0 V | 0.0 V |
| IXTP24P085T max Vth | TL072 weakest | 0.0 V | 0.0 V | 0.0 V |
| IXTP24P085T max Vth | OPA2171 (RRO) | 0.0 V | 0.0 V | 0.0 V |

## 2. Idle operating point (no audio, full volume), 24 V, 12 ohm, 25 C
| Q3 | U4 | 24Vbus | Q3 gate | Vsg | P(Q3) |
|---|---|---|---|---|---|
| IRF9540N min Vth | TL072 weakest | 23.29 | 21.07 | 2.93 | 1.4 W |
| IRF9540N min Vth | OPA2171 (RRO) | 12.08 | 21.39 | 2.61 | 12.0 W |
| IRF9540N max Vth | TL072 weakest | 12.08 | 19.39 | 4.61 | 12.0 W |
| IRF9540N max Vth | OPA2171 (RRO) | 12.08 | 19.39 | 4.61 | 12.0 W |
| IRF9540N sorted >= 3.2 V | TL072 weakest | 12.08 | 20.19 | 3.81 | 12.0 W |
| IRF9540N sorted >= 3.2 V | OPA2171 (RRO) | 12.08 | 20.19 | 3.81 | 12.0 W |
| IXTP24P085T min Vth | TL072 weakest | 12.26 | 21.01 | 2.99 | 12.0 W |
| IXTP24P085T min Vth | OPA2171 (RRO) | 12.08 | 21.01 | 2.99 | 12.0 W |
| IXTP24P085T max Vth | TL072 weakest | 12.08 | 19.01 | 4.99 | 12.0 W |
| IXTP24P085T max Vth | OPA2171 (RRO) | 12.08 | 19.01 | 4.99 | 12.0 W |

## 3. Loop gain at R23 (Middlebrook): crossover / phase margin, 24 V, 25 C
| Q3 | U4 | 3 ohm | 12 ohm | 1 kohm |
|---|---|---|---|---|
| IRF9540N min Vth | TL072 typical | 766 kHz / 64 deg | 632 kHz / 58 deg | 63 kHz / 84 deg |
| IRF9540N min Vth | OPA2171 (RRO) | 766 kHz / 51 deg | 632 kHz / 49 deg | 63 kHz / 83 deg |
| IRF9540N max Vth | TL072 typical | 737 kHz / 66 deg | 608 kHz / 60 deg | 63 kHz / 83 deg |
| IRF9540N max Vth | OPA2171 (RRO) | 709 kHz / 55 deg | 608 kHz / 51 deg | 63 kHz / 83 deg |
| IRF9540N sorted >= 3.2 V | TL072 typical | 766 kHz / 64 deg | 632 kHz / 58 deg | 63 kHz / 84 deg |
| IRF9540N sorted >= 3.2 V | OPA2171 (RRO) | 737 kHz / 53 deg | 632 kHz / 49 deg | 63 kHz / 83 deg |
| IXTP24P085T min Vth | TL072 typical | 766 kHz / 57 deg | 657 kHz / 49 deg | 66 kHz / 82 deg |
| IXTP24P085T min Vth | OPA2171 (RRO) | 737 kHz / 45 deg | 632 kHz / 40 deg | 66 kHz / 82 deg |
| IXTP24P085T max Vth | TL072 typical | 737 kHz / 59 deg | 632 kHz / 51 deg | 66 kHz / 82 deg |
| IXTP24P085T max Vth | OPA2171 (RRO) | 683 kHz / 50 deg | 608 kHz / 43 deg | 66 kHz / 82 deg |

## 4. 1 kHz, 0.8 V peak at the jack, full volume, 24 V, 12 ohm, Q3 hot
| Q3 | U4 | 24Vbus min..max | THD | max U4A input (LOOP_FB / LOOP_INN) |
|---|---|---|---|---|
| IRF9540N min Vth | TL072 weakest | 23.5 .. 23.5 V | stuck | 19.1 / 16.8 V |
| IRF9540N min Vth | TL072 typical | 3.4 .. 20.7 V | 0.60 % | 16.7 / 16.7 V |
| IRF9540N min Vth | OPA2171 (RRO) | 3.4 .. 20.7 V | 0.60 % | 16.7 / 16.7 V |
| IRF9540N max Vth | TL072 weakest | 3.4 .. 20.7 V | 0.60 % | 16.7 / 16.7 V |
| IRF9540N max Vth | TL072 typical | 3.4 .. 20.7 V | 0.60 % | 16.7 / 16.7 V |
| IRF9540N max Vth | OPA2171 (RRO) | 3.4 .. 20.7 V | 0.60 % | 16.7 / 16.7 V |
| IRF9540N sorted >= 3.2 V | TL072 weakest | 3.4 .. 20.7 V | 0.60 % | 16.7 / 16.7 V |
| IRF9540N sorted >= 3.2 V | TL072 typical | 3.4 .. 20.7 V | 0.60 % | 16.7 / 16.7 V |
| IRF9540N sorted >= 3.2 V | OPA2171 (RRO) | 3.4 .. 20.7 V | 0.60 % | 16.7 / 16.7 V |
| IXTP24P085T min Vth | TL072 weakest | 23.6 .. 23.6 V | stuck | 19.2 / 16.8 V |
| IXTP24P085T min Vth | TL072 typical | 3.4 .. 20.8 V | 0.52 % | 16.7 / 16.7 V |
| IXTP24P085T min Vth | OPA2171 (RRO) | 3.4 .. 20.8 V | 0.52 % | 16.7 / 16.7 V |
| IXTP24P085T max Vth | TL072 weakest | 3.4 .. 20.8 V | 0.52 % | 16.7 / 16.7 V |
| IXTP24P085T max Vth | TL072 typical | 3.4 .. 20.8 V | 0.52 % | 16.7 / 16.7 V |
| IXTP24P085T max Vth | OPA2171 (RRO) | 3.4 .. 20.8 V | 0.52 % | 16.7 / 16.7 V |
