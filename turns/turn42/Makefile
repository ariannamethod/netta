CC = cc
CFLAGS = -O2 -std=c11 -Wall -Wextra -Wpedantic -Werror

.PHONY: all
all:
	$(MAKE) -C ../turn38 all
	mkdir -p .build
	sed 's/^int main(int argc, char \*\*argv) {$$/int turn38_boundary_main(int argc, char **argv) {/' ../turn38/boundary.c > .build/turn38_core.c
	test "$$(diff ../turn38/boundary.c .build/turn38_core.c | grep -c '^[<>]')" = 2
	$(CC) $(CFLAGS) -I../turn34 switch_wealth.c ../../byte_recurrence/frontend.c ../../portable_recurrence/recurrence.c -lm -o episode
