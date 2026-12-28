CC = cc
CFLAGS = -O2 -std=c11 -Wall -Wextra -Wpedantic -Werror

.PHONY: all clean
all:
	$(MAKE) -C ../turn46 all
	$(CC) $(CFLAGS) -I../turn34 memory_proposal.c ../../byte_recurrence/frontend.c ../../portable_recurrence/recurrence.c -lm -o episode

clean:
	rm -f episode
