# Figure generation for the MCI / LLM-coder manuscript.
# Reproduces fig1 (calibration effect) and fig2 (adjusted inverted-U).
# Usage:  Rscript docs/figures/make_figures.R
# Writes fig1_calibration.pdf / .png and fig2_invertedU.pdf / .png
# next to this script.

library(ggplot2)

# resolve output dir = this script's dir (falls back to cwd)
args <- commandArgs(trailingOnly = FALSE)
fa   <- sub("^--file=", "", args[grep("^--file=", args)])
outdir <- if (length(fa)) dirname(normalizePath(fa)) else getwd()

okabe_gray   <- "#8C8C8C"
okabe_orange <- "#E69F00"
okabe_blue   <- "#0072B2"

base_theme <- theme_classic(base_size = 9) +
  theme(text = element_text(family = "serif"),
        axis.line = element_line(linewidth = 0.3),
        legend.position = "top",
        legend.title = element_blank())

## ---- Fig 1: LOO calibration lifts agreement (Study 1 -> Study 2) ----
metrics <- c("Spearman~rho", "Sensitivity", "Specificity")
df1 <- data.frame(
  metric    = factor(rep(metrics, each = 2), levels = metrics),
  condition = factor(rep(c("Zero-shot", "LOO calibration"), 3),
                     levels = c("Zero-shot", "LOO calibration")),
  value     = c(0.456, 0.703,  0.974, 0.961,  0.378, 0.662)
)

fig1 <- ggplot(df1, aes(metric, value, fill = condition)) +
  geom_col(position = position_dodge(0.8), width = 0.7, colour = "white") +
  geom_text(aes(label = sprintf("%.2f", value)),
            position = position_dodge(0.8), vjust = -0.4, size = 2.6) +
  scale_fill_manual(values = c("Zero-shot" = okabe_gray,
                               "LOO calibration" = okabe_orange)) +
  scale_x_discrete(labels = c("Spearman~rho" = expression(Spearman~rho),
                              "Sensitivity" = "Sensitivity",
                              "Specificity" = "Specificity")) +
  scale_y_continuous(limits = c(0, 1.08), expand = c(0, 0)) +
  labs(x = NULL, y = "Agreement with human baseline") +
  base_theme

ggsave(file.path(outdir, "fig1_calibration.pdf"), fig1, width = 4.3, height = 3.0)
ggsave(file.path(outdir, "fig1_calibration.png"), fig1, width = 4.3, height = 3.0, dpi = 200)

## ---- Fig 2: adjusted inverted-U (Study 3, from full-model coefficients) ----
# centered quadratic coefficients from Table (full model)
b1 <- -35.97; b2 <- 14.58
sbar <- 2.04 - (-b1 / (2 * b2))          # centering mean -> raw vertex = 2.04
s  <- seq(0, 4, length.out = 200)
sc <- s - sbar
rank_pred <- b1 * sc + b2 * sc^2
pop <- -(rank_pred - min(rank_pred))     # invert so peak points up
d2 <- data.frame(s = s, pop = pop)

vx <- 2.04
vy <- -(b1 * (vx - sbar) + b2 * (vx - sbar)^2 - min(rank_pred))

fig2 <- ggplot(d2, aes(s, pop)) +
  annotate("rect", xmin = 1, xmax = 2, ymin = -Inf, ymax = Inf,
           fill = okabe_blue, alpha = 0.07) +
  annotate("rect", xmin = 1.03, xmax = 3.06, ymin = -Inf, ymax = Inf,
           fill = okabe_orange, alpha = 0.10) +
  geom_line(colour = okabe_blue, linewidth = 1) +
  annotate("point", x = vx, y = vy, colour = okabe_orange, size = 3) +
  annotate("segment", x = vx, xend = 3.0, y = vy, yend = vy,
           colour = "#555555", linewidth = 0.3) +
  annotate("text", x = 3.05, y = vy, hjust = 0, vjust = 1, size = 2.6,
           label = "peak = 2.04\n95% CI [1.03, 3.06]") +
  annotate("text", x = 1.5, y = 0.92 * min(pop), size = 2.4, colour = "#333333",
           label = "Predicted optimum (1-2)") +
  annotate("text", x = 0.05, y = 0.02 * min(pop), hjust = 0, vjust = 1, size = 2.2,
           colour = "#666666", label = "more popular ↑") +
  scale_x_continuous(breaks = 0:4, limits = c(-0.1, 4.1)) +
  labs(x = "MCI violation count (counterintuitiveness)",
       y = "Model-predicted popularity\n(adjusted, arb. units)") +
  base_theme +
  theme(axis.text.y = element_blank(), axis.ticks.y = element_blank(),
        legend.position = "none")

ggsave(file.path(outdir, "fig2_invertedU.pdf"), fig2, width = 4.3, height = 3.0)
ggsave(file.path(outdir, "fig2_invertedU.png"), fig2, width = 4.3, height = 3.0, dpi = 200)

cat("saved fig1, fig2 to", outdir, "\n")
