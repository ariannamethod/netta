# Turn43 raw: the shape of revocation

switched-tail bits over cold, world351 (reader receipt, 114688 forecasts, max error 6.978e-12):

- learned: 333.496942
- learned_zeroed: 353.140130
- mirror: 351.036928
- mirror_zeroed: 354.470881
- coarse: 341.700030
- pooled: 116.137600
- cold: 0.000000

- gap (mirror − learned): 17.539985482423 — Turn39/42 quote reproduced
- zero_gain_learned zg = 19.643188 bits = 123.74% of Turn42's transfer 15.873934
- zero_loss_mirror zl = -3.433953 bits = -22.39% of Turn42's reciprocal 15.338646 — negative: zeroing HELPS the mirror life
- learned_zeroed beats the mirror baseline by 2.103203 bits; mirror_zeroed is the best arm overall, 3.433953 over its own baseline

where the bits move (target record vs elsewhere, post-switch received sums):

- learned_zeroed: local candidate +19.643188, local received +25.494071, carried to other records -5.850883
- mirror_zeroed: local candidate +3.433953, local received +3.518985, carried to other records -0.085032

snapshot at t8192 (pre-zero, reader): [23.281314703464112, -3.6624957871271793, 5.410420460244321, -0.25793516478914413]
writer snapshot equals Turn42 RESULT exactly; reader snapshot equals Turn42 VERIFY exactly (READER_REPAIR.json).
