## LLM Reasoning Robustness: Impact of Noise and Temperature on ARC Tasks
## Overview

This repository contains the implementation, experimental framework, and evaluation results for the research study:

"Impact of Noise on LLM Models Performance in Abstraction and Reasoning Corpus (ARC) Tasks with Model Temperature Considerations"

The project investigates how input noise and temperature settings affect the reasoning performance of Large Language Models (LLMs) on the Abstraction and Reasoning Corpus (ARC) benchmark.

## Research Motivation

Recent advances in Large Language Models (LLMs) have demonstrated remarkable capabilities across a wide range of tasks. However, their ability to perform structured reasoning, abstraction, and generalization remains an active area of research.

The Abstraction and Reasoning Corpus (ARC) benchmark provides a challenging evaluation framework designed to assess whether AI systems can solve novel reasoning problems beyond memorization and pattern matching.

This study explores the robustness of state-of-the-art LLMs under varying levels of input noise and temperature configurations to better understand their limitations in abstract reasoning tasks.

## Objectives
Evaluate LLM performance on ARC reasoning tasks.
Measure the impact of input noise on model accuracy.
Analyze the effect of temperature settings on reasoning behavior.
Compare robustness across different model architectures.
Identify structural weaknesses affecting generalization and reasoning capabilities.
Models Evaluated

The study evaluates the following Large Language Models:

GPT-4o
DeepSeek R1
LLaMA 3.2
Key Findings
Zero-Noise Performance
GPT-4o successfully solved all evaluated ARC tasks.
DeepSeek R1 and LLaMA 3.2 failed to solve the evaluated tasks under identical conditions.
Impact of Noise
Performance consistently degraded as noise levels increased.
All evaluated models exhibited sensitivity to input perturbations.
Noise negatively affected abstraction and reasoning capabilities regardless of architecture.
Temperature Analysis
Model temperature influenced reasoning consistency.
Higher temperature settings generally introduced greater variability in task performance.
Research Insight

The findings suggest that current LLMs remain vulnerable to noisy and uncertain inputs, highlighting a gap between benchmark performance and real-world robustness. While some models demonstrate strong reasoning abilities under ideal conditions, their susceptibility to perturbations raises concerns regarding reliability in practical deployment scenarios.


## Methodology
Evaluate baseline model performance on ARC tasks.
Introduce controlled noise into input prompts.
Execute experiments across multiple temperature settings.
Measure task success rates and reasoning consistency.
Compare robustness across model architectures.
Research Contributions
Systematic evaluation of LLM robustness under noisy conditions.
Comparative analysis of GPT-4o, DeepSeek R1, and LLaMA 3.2.
Investigation of temperature-driven performance variations.
Insights into limitations of current reasoning-capable LLMs.
Recommendations for improving generalization and resilience in future AI systems.
Paper

Impact of Noise on LLM Models Performance in Abstraction and Reasoning Corpus (ARC) Tasks with Model Temperature Considerations

Paper: https://arxiv.org/abs/2504.15903