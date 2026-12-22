CC = cc
CFLAGS = -O2 -std=c11 -Wall -Wextra -Wpedantic -Werror

.PHONY: all
all:
	$(MAKE) -C ../turn37 all
	$(CC) $(CFLAGS) -I../turn34 boundary.c ../../byte_recurrence/frontend.c ../../portable_recurrence/recurrence.c -lm -o episode
