## Gen1 (original 151) MCI -> popularity CLMM
## DV: ranking (ordinal tiers, quartile-binned within Gen1) ~ MCI(quad) + legendary + movie
## Random intercept: evolution family (root dex of each evo line)
library(readxl)
library(dplyr)
library(ordinal)

BASE <- ".." # run from code/; paths are relative to repo root
meta <- read.csv(file.path(BASE, "data/metadata.csv"), fileEncoding = "UTF-8")
rank <- read_excel(file.path(BASE, "data/ranking.xlsx"))
movie <- read.csv(file.path(BASE, "data/movie_protagonists.csv"), fileEncoding = "UTF-8")

# evolution family = root dex_no of each Gen1 evo line (hand-coded, standard Gen1 families)
family_map <- c(
  1,1,1, 4,4,4, 7,7,7, 10,10,10, 13,13,13, 16,16,16,
  19,19, 21,21, 23,23, 25,25, 27,27, 29,29,29, 32,32,32,
  35,35, 37,37, 39,39, 41,41, 43,43,43, 46,46, 48,48,
  50,50, 52,52, 54,54, 56,56, 58,58, 60,60,60, 63,63,63,
  66,66,66, 69,69,69, 72,72, 74,74,74, 77,77, 79,79,
  81,81, 83, 84,84, 86,86, 88,88, 90,90, 92,92,92,
  95, 96,96, 98,98, 100,100, 102,102, 104,104,
  106, 107, 108, 109,109, 111,111, 113, 114, 115,
  116,116, 118,118, 120,120, 122, 123, 124, 125, 126,
  127, 128, 129,129, 131, 132, 133,133,133,133,
  137, 138,138, 140,140, 142, 143, 144, 145, 146,
  147,147,147, 150, 151
)
stopifnot(length(family_map) == 151)

legendary_dex <- c(144, 145, 146, 150, 151)

df <- meta %>%
  transmute(dex_no, name = name_h, mci = n_viol_h) %>%
  left_join(rank, by = "name") %>%
  left_join(movie %>% transmute(dex_no, has_movie = 1L), by = "dex_no") %>%
  mutate(
    has_movie = coalesce(has_movie, 0L),
    legendary = as.integer(dex_no %in% legendary_dex),
    family = factor(family_map),
    mci_c = mci - mean(mci)
  )

stopifnot(all(!is.na(df$ranking)))

# DV: quartile-binned popularity tier within Gen1 (1=most popular ... 4=least popular)
df$pop_tier <- factor(ntile(df$ranking, 4), levels = 1:4, ordered = TRUE)
cat("Tier sizes:\n"); print(table(df$pop_tier))
cat("\nMCI distribution:\n"); print(table(df$mci))
cat("Legendary N:", sum(df$legendary), " Movie N:", sum(df$has_movie), " Families:", nlevels(df$family), "\n\n")

cat("=== Separation check: legendary/movie vs pop_tier ===\n")
print(table(df$legendary, df$pop_tier))
print(table(df$has_movie, df$pop_tier))
cat("All 5 legendaries and both movie Pokemon (Mewtwo/Mew, itself a legendary subset) fall in tier 1.\n")
cat("=> legendary/movie perfectly predict tier1 in this N=151 subsample (quasi-complete separation).\n")
cat("=> MLE coefficients for legendary/has_movie are not identifiable jointly with mci; dropped from the\n")
cat("   main CLMM and reported descriptively instead.\n\n")

m0 <- clmm(pop_tier ~ mci_c + I(mci_c^2) + (1 | family), data = df)
cat("=== CLMM: pop_tier ~ mci_c + mci_c^2 + (1|family) ===\n")
print(summary(m0))

cat("\n=== Linear-only comparison (no quadratic term) ===\n")
m1 <- clmm(pop_tier ~ mci_c + (1 | family), data = df)
print(summary(m1))

cat("\n=== LRT: quadratic term ===\n")
print(anova(m1, m0))

cat("\n=== Random-effect necessity check (family) ===\n")
m_nore <- clm(pop_tier ~ mci_c + I(mci_c^2), data = df)
cat("clmm logLik:", logLik(m0), " clm (no RE) logLik:", logLik(m_nore), "\n")
cat("LRT for family RE (chibar, 1 df at boundary, halve the p-value):\n")
lr <- 2 * (logLik(m0) - logLik(m_nore))
cat("LR stat:", lr, " p (0.5*chisq1):", 0.5 * pchisq(lr, df = 1, lower.tail = FALSE), "\n")

cat("\n=== Descriptive: legendary/movie vs mean ranking (raw, lower=more popular) ===\n")
print(df %>% group_by(legendary) %>% summarise(mean_rank = mean(ranking), n = n()))
print(df %>% group_by(has_movie) %>% summarise(mean_rank = mean(ranking), n = n()))
cat("Wilcoxon (legendary vs non): ")
print(wilcox.test(ranking ~ legendary, data = df))
