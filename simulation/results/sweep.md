# sim_sweep.py results

## 1. Idle operating point (no audio), full volume
| +24V | +15V | Q3 Vth | TL072 | load | 24Vbus | Q3 gate | Vsg | P(Q3) |
|---|---|---|---|---|---|---|---|---|
| 24 | 14.76 | -3.2 | typ | 12 | 12.08 | 20.19 | 3.81 | 12.0 W |
| 21.6 | 14.3 | -3.2 | typ | 12 | 11.70 | 17.80 | 3.80 | 9.7 W |
| 26.4 | 15.2 | -3.2 | typ | 12 | 12.44 | 22.58 | 3.82 | 14.5 W |
| 24 | 14.76 | -2.0 | min swing | 1000 | 23.99 | 21.07 | 2.93 | 0.0 W |
| 24 | 14.76 | -4.0 | min swing | 3 | 12.08 | 18.72 | 5.28 | 48.0 W |
| 21.6 | 15.2 | -4.0 | min swing | 3 | 12.44 | 16.30 | 5.30 | 38.0 W |
| 26.4 | 14.3 | -2.0 | min swing | 1000 | 26.39 | 23.47 | 2.93 | 0.0 W |
| 24 | 14.76 | -2.0 | min swing | 12 | 23.29 | 21.07 | 2.93 | 1.4 W |
| 24 | 14.76 | -2.5 | min swing | 12 | 24.74 | 21.07 | 2.93 | -1.5 W |
| 24 | 14.76 | -2.0 | typ | 12 | 12.08 | 21.39 | 2.61 | 12.0 W |
| 24 | 14.76 | -2.0 | rail-to-rail | 12 | 12.08 | 21.39 | 2.61 | 12.0 W |
| 24 | 14.76 | -3.2 | typ | 3 | 12.08 | 19.52 | 4.48 | 48.0 W |

## 2. Loop gain (Middlebrook injection at R23): crossover and phase margin
| load | Q3 Vth | +24V | crossover | phase margin |
|---|---|---|---|---|
| 3 ohm | -2.0 | 24 | 766 kHz | 64 deg |
| 3 ohm | -3.2 | 21.6 | 683 kHz | 69 deg |
| 3 ohm | -3.2 | 24 | 766 kHz | 64 deg |
| 3 ohm | -3.2 | 26.4 | 796 kHz | 62 deg |
| 3 ohm | -4.0 | 24 | 737 kHz | 66 deg |
| 6 ohm | -2.0 | 24 | 737 kHz | 57 deg |
| 6 ohm | -3.2 | 21.6 | 657 kHz | 63 deg |
| 6 ohm | -3.2 | 24 | 709 kHz | 59 deg |
| 6 ohm | -3.2 | 26.4 | 737 kHz | 58 deg |
| 6 ohm | -4.0 | 24 | 709 kHz | 59 deg |
| 12 ohm | -2.0 | 24 | 632 kHz | 58 deg |
| 12 ohm | -3.2 | 21.6 | 585 kHz | 61 deg |
| 12 ohm | -3.2 | 24 | 632 kHz | 58 deg |
| 12 ohm | -3.2 | 26.4 | 657 kHz | 56 deg |
| 12 ohm | -4.0 | 24 | 608 kHz | 60 deg |
| 48 ohm | -2.0 | 24 | 414 kHz | 65 deg |
| 48 ohm | -3.2 | 21.6 | 399 kHz | 66 deg |
| 48 ohm | -3.2 | 24 | 414 kHz | 65 deg |
| 48 ohm | -3.2 | 26.4 | 431 kHz | 64 deg |
| 48 ohm | -4.0 | 24 | 414 kHz | 65 deg |
| 200 ohm | -2.0 | 24 | 200 kHz | 77 deg |
| 200 ohm | -3.2 | 21.6 | 200 kHz | 76 deg |
| 200 ohm | -3.2 | 24 | 200 kHz | 76 deg |
| 200 ohm | -3.2 | 26.4 | 208 kHz | 76 deg |
| 200 ohm | -4.0 | 24 | 200 kHz | 76 deg |
| 1000 ohm | -2.0 | 24 | 63 kHz | 84 deg |
| 1000 ohm | -3.2 | 21.6 | 63 kHz | 83 deg |
| 1000 ohm | -3.2 | 24 | 63 kHz | 84 deg |
| 1000 ohm | -3.2 | 26.4 | 63 kHz | 84 deg |
| 1000 ohm | -4.0 | 24 | 63 kHz | 83 deg |
| 3 ohm | -2.0, rail-to-rail op-amp | 24 | 766 kHz | 64 deg |
| 12 ohm | -2.0, rail-to-rail op-amp | 24 | 632 kHz | 58 deg |
| 1000 ohm | -2.0, rail-to-rail op-amp | 24 | 63 kHz | 84 deg |

## 3. Frequency response, jack -> 24Vbus
| volume | load | Q3 Vth | gain @1 kHz | peaking | high -3 dB | low -3 dB |
|---|---|---|---|---|---|---|
| 100 % | 3 ohm | -3.2 | 10.7 V/V (20.6 dB) | 0.00 dB | 178 kHz | 1.7 Hz |
| 100 % | 12 ohm | -2.0 | 10.8 V/V (20.7 dB) | 0.00 dB | 252 kHz | 1.7 Hz |
| 100 % | 12 ohm | -3.2 | 10.8 V/V (20.7 dB) | 0.00 dB | 252 kHz | 1.7 Hz |
| 100 % | 12 ohm | -4.0 | 10.8 V/V (20.7 dB) | 0.00 dB | 252 kHz | 1.7 Hz |
| 100 % | 1000 ohm | -3.2 | 11.0 V/V (20.8 dB) | 0.14 dB | 71 kHz | 1.7 Hz |
| 50 % | 12 ohm | -3.2 | 5.4 V/V (14.7 dB) | 0.00 dB | 252 kHz | 1.5 Hz |
| 10 % | 12 ohm | -3.2 | 1.1 V/V (0.7 dB) | 0.00 dB | 252 kHz | 0.0 Hz |

## 4. Large signal, 1 kHz, full volume, 12 ohm: bus swing and THD vs jack level
| case | 0.2 Vpk | 0.4 Vpk | 0.6 Vpk | 0.8 Vpk | 1.0 Vpk |
|---|---|---|---|---|---|
| typical parts, 24 V | 9.9..14.2 V, 0.1 % | 7.7..16.4 V, 0.2 % | 5.6..18.6 V, 0.4 % | 3.4..20.7 V, 0.6 % | 1.3..22.9 V, 1.0 % |
| low supply 21.6 V | 10.3..14.6 V, 0.1 % | 8.1..16.8 V, 0.2 % | 5.9..18.9 V, 0.4 % | 3.8..20.9 V, 0.7 % | 1.7..21.3 V, 11.1 % |
| high supply 26.4 V | 9.5..13.9 V, 0.1 % | 7.4..16.0 V, 0.3 % | 5.2..18.2 V, 0.4 % | 3.1..20.4 V, 0.6 % | 1.0..22.5 V, 1.1 % |
| Q3 Vth -2 V + weakest TL072 | 23.3..23.3 V, no swing | 23.3..23.3 V, no swing | 23.3..23.3 V, no swing | 23.3..23.3 V, no swing | 23.3..23.3 V, no swing |
| 21.6 V + Q3 Vth -2 V + weakest TL072 | 21.0..21.0 V, no swing | 21.0..21.0 V, no swing | 21.0..21.0 V, no swing | 21.0..21.0 V, no swing | 21.0..21.0 V, no swing |
| Q3 Vth -2.5 V + weakest TL072 | 9.9..14.2 V, 0.1 % | 8.1..16.4 V, 3.4 % | 7.0..18.6 V, 10.6 % | 6.5..20.7 V, 16.5 % | 6.3..22.9 V, 22.5 % |
| Q3 Vth -2 V + typical TL072 | 9.9..14.2 V, 0.1 % | 7.7..16.4 V, 0.2 % | 5.6..18.6 V, 0.4 % | 3.4..20.7 V, 0.6 % | 1.3..22.9 V, 1.0 % |
| Q3 Vth -2 V + rail-to-rail op-amp | 9.9..14.2 V, 0.1 % | 7.7..16.4 V, 0.2 % | 5.6..18.6 V, 0.4 % | 3.4..20.7 V, 0.6 % | 1.3..22.9 V, 1.0 % |
| 21.6 V + Q3 Vth -2 V + rail-to-rail op-amp | 9.9..14.2 V, 0.1 % | 7.7..16.4 V, 0.2 % | 5.6..18.6 V, 0.4 % | 3.4..20.7 V, 0.6 % | 1.3..21.3 V, 8.7 % |

## 5. Step response (+-0.1 V square at the jack, full volume)
| load | overshoot | 10-90 % rise |
|---|---|---|
| 3 ohm | 1 % | 2.2 us |
| 12 ohm | 0 % | 1.7 us |
| 200 ohm | 0 % | 1.8 us |
| 1000 ohm | 0 % | 3.5 us |

## 6. Full chain: modulator + switching half-bridge (ASSUMED transformer: 5 uH leakage, 50 uH magnetising, arc 3 ohm), 1 kHz 0.5 Vpk
| carrier | +24V | 24Vbus | Q3 gate | primary current pk | THD of the bus (1 kHz) |
|---|---|---|---|---|---|
| 34 kHz | 24 | 6.6..17.5 V (avg), 4.7..20.8 V (with ripple) | 19.6..21.2 V | 3.3 A | 0.2 % |
| 46 kHz | 24 | 6.6..17.5 V (avg), 4.8..22.0 V (with ripple) | 19.6..21.5 V | 2.9 A | 0.2 % |
| 66 kHz | 24 | 6.6..17.5 V (avg), 4.8..23.2 V (with ripple) | 19.7..21.8 V | 2.6 A | 0.2 % |
| 46 kHz | 21.6 | 6.6..17.5 V (avg), 4.8..22.0 V (with ripple) | 17.2..19.2 V | 2.9 A | 0.1 % |
| 46 kHz | 26.4 | 6.6..17.5 V (avg), 4.8..22.0 V (with ripple) | 22.0..23.8 V | 2.9 A | 0.2 % |
