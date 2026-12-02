/*
 * ADWIN (Bifet & Gavalda, SDM 2007), ADWIN2 exponential-histogram version, for 0/1 streams.
 * Settings follow river's ADWIN defaults: delta = 0.002, clock = 32, max_buckets = 5,
 * min_window_length = 5, grace_period = 10.
 * Many independent streams are kept in flat arrays; stream s owns rows [s*ROWS, (s+1)*ROWS).
 * For 0/1 data the variance of any bucket follows from its sum, so only sums are stored.
 * One-sided use: a cut is a change in either direction (the window is shrunk as in ADWIN),
 * but an alarm is raised only if the error rate of the newer part exceeds the older part.
 */
#include <math.h>
#include <string.h>

#define ROWS 26
#define MB 5                       /* max buckets per row */
#define MINW 5.0
#define CLOCK 32
#define GRACE 10

typedef struct {
    int    cnt[ROWS];              /* buckets in row k (size 2^k), oldest first */
    double sum[ROWS][MB + 1];
    double width, total;
    long   tick;
    int    nrows;
} Win;

int adwin_state_size(void) { return (int)sizeof(Win); }

void adwin_reset(Win *w, int n) { memset(w, 0, sizeof(Win) * (size_t)n); }

static void insert(Win *w, double x) {
    /* append newest bucket to row 0 */
    w->sum[0][w->cnt[0]++] = x;
    w->width += 1.0; w->total += x;
    if (w->nrows < 1) w->nrows = 1;
    for (int k = 0; k < ROWS - 1 && w->cnt[k] > MB; k++) {
        double s = w->sum[k][0] + w->sum[k][1];         /* merge two oldest */
        memmove(&w->sum[k][0], &w->sum[k][2], sizeof(double) * (size_t)(w->cnt[k] - 2));
        w->cnt[k] -= 2;
        w->sum[k + 1][w->cnt[k + 1]++] = s;
        if (w->nrows < k + 2) w->nrows = k + 2;
    }
}

static void drop_oldest(Win *w) {
    for (int k = w->nrows - 1; k >= 0; k--) {
        if (w->cnt[k] > 0) {
            double sz = ldexp(1.0, k), s = w->sum[k][0];
            memmove(&w->sum[k][0], &w->sum[k][1], sizeof(double) * (size_t)(w->cnt[k] - 1));
            w->cnt[k]--;
            w->width -= sz; w->total -= s;
            if (w->cnt[k] == 0 && k == w->nrows - 1) w->nrows--;
            return;
        }
    }
}

/* returns 1 if an upward change in the error rate was detected */
static int update(Win *w, double x, double delta) {
    insert(w, x);
    w->tick++;
    int alarm = 0;
    if (w->tick % CLOCK != 0 || w->width <= GRACE) return 0;
    int reduce = 1;
    while (reduce) {
        reduce = 0;
        double n0 = 0, u0 = 0, n1 = w->width, u1 = w->total;
        double var = (w->total - w->total * w->total / w->width) / w->width;   /* variance of 0/1 window */
        double dprime = log(2.0 * log(w->width) / delta);
        for (int k = w->nrows - 1; k >= 0 && !reduce; k--) {
            double sz = ldexp(1.0, k);
            for (int b = 0; b < w->cnt[k]; b++) {
                n0 += sz; n1 -= sz; u0 += w->sum[k][b]; u1 -= w->sum[k][b];
                if (n1 < MINW) break;
                if (n0 < MINW) continue;
                double diff = u0 / n0 - u1 / n1;
                double mrec = 1.0 / (n0 - MINW + 1.0) + 1.0 / (n1 - MINW + 1.0);
                double eps = sqrt(2.0 * mrec * var * dprime) + 2.0 / 3.0 * dprime * mrec;
                if (fabs(diff) >= eps) {
                    reduce = 1;
                    if (diff < 0) alarm = 1;           /* newer error rate higher */
                    drop_oldest(w);
                    break;
                }
            }
        }
        if (w->width <= GRACE) break;
    }
    return alarm;
}

/* batch update: streams ids[i] receive values x[i]; alarm[i] set to 0/1 */
void adwin_update(Win *w, int n, const int *ids, const double *x, double delta, int *alarm) {
    for (int i = 0; i < n; i++) alarm[i] = update(&w[ids[i]], x[i], delta);
}
