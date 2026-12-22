/* Turn40 preflight: the functional predicate on crafted rows. */
#include ".build/turn40_core.c"

int main(void) {
    Branch x = {0}, y = {0};
    x.counts[0]=1; x.counts[1]=2;  y.counts[0]=2; y.counts[1]=4;
    printf("prop12_24=%d\n", functional_rows_equal(&x,&y));
    y.counts[1]=3;
    printf("edge12_13=%d\n", functional_rows_equal(&x,&y));
    Branch z0 = {0}, z1 = {0};
    printf("zero_zero=%d\n", functional_rows_equal(&z0,&z1));
    z1.counts[0]=1;
    printf("zero_pos=%d\n", functional_rows_equal(&z0,&z1));
    return 0;
}
