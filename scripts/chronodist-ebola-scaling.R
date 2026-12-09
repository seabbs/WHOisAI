# Redraw the speed figure of the chronodist Ebola article at 300 dpi.
#
# Source: vignettes/articles/ebola.Rmd.orig, chunks "speed" and
# "scaling-plot", in seabbs/chronodist (main). The article stores no fit
# results, so the values below are read off its figure
# (vignettes/articles/figures/ebola-scaling-plot-1.png). The run times
# with 500 cases are the exact values given in the article text. The
# other values match the article's ESS per second ratios to within 1%.
#
# Usage: Rscript scripts/chronodist-ebola-scaling.R

library(ggplot2)
library(epidist)

models <- c(
  "chronodist, defaults",
  "chronodist, approximating chronofix",
  "chronofix"
)
speed <- data.frame(
  model = rep(models, each = 3),
  n = rep(c(250, 500, 1000), times = 3),
  seconds = c(
    135.7, 319, 829.6,
    18.72, 15, 31.09,
    524.7, 974, 1398
  ),
  ess_per_s = c(
    6.233, 3.154, 1.116,
    52.90, 85.26, 38.08,
    1.421, 0.3469, 0.4638
  )
)
speed_long <- rbind(
  data.frame(
    model = speed$model, n = speed$n,
    what = "Run time (seconds)", value = speed$seconds
  ),
  data.frame(
    model = speed$model, n = speed$n,
    what = "Minimum bulk ESS per second", value = speed$ess_per_s
  )
)
speed_long$model <- factor(speed_long$model, models)

p_speed <- ggplot(speed_long, aes(x = n, y = value, colour = model)) +
  geom_line() +
  geom_point() +
  scale_x_log10() +
  scale_y_log10() +
  facet_wrap(~what, scales = "free_y") +
  labs(x = "Cases in the line list", y = NULL, colour = NULL) +
  scale_colour_epidist() +
  theme_epidist()

ggsave(
  "figures/chronodist-ebola-scaling.png", p_speed,
  width = 8, height = 3.5, dpi = 300, bg = "white"
)
