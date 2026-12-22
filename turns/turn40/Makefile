CC = cc
CFLAGS = -O2 -std=c11 -Wall -Wextra -Wpedantic -Werror

.PHONY: all
all:
	$(MAKE) -C ../turn39 all
	mkdir -p .build
	sed 's/^int main(int argc, char \*\*argv) {$$/int turn38_boundary_main(int argc, char **argv) {/' ../turn38/boundary.c > .build/turn38_core.c
	test "$$(diff ../turn38/boundary.c .build/turn38_core.c | grep -c '^[<>]')" = 2
	sed -e 's/^int main(int argc, char \*\*argv) {$$/int turn39_unique_main(int argc, char **argv) {/' -e 's|#include "\.build/turn38_core\.c"|#include "turn38_core.c"|' ../turn39/unique_voice.c > .build/turn39_core.c
	test "$$(diff ../turn39/unique_voice.c .build/turn39_core.c | grep -c '^[<>]')" = 4
	$(CC) $(CFLAGS) -I../turn34 functional_voice.c ../../byte_recurrence/frontend.c ../../portable_recurrence/recurrence.c -lm -o episode
