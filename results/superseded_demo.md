# Superseded vs. Active Circular Handling Demonstration

## Query: Which RBI circular currently governs digital lending, and what happened to the September 2022 Digital Lending Guidelines and June 2023 DLG Guidelines?

### 1. Without Superseded Filtering (`exclude_superseded=False`)
- **Retrieved Docs:** `['RBI_DL_2022 (superseded)', 'RBI_DLG_2023 (superseded)', 'RBI_DL_2025 (active)', 'RBI_DL_2022 (superseded)', 'RBI_DLG_2023 (superseded)']`
- **Answer:** The current regulatory framework for digital lending is the **Reserve Bank of India (Digital Lending) Directions, 2025 dated May 8, 2025**.  
- The **September 2022 Digital Lending Guidelines** were **repealed** and superseded by the 2025

### 2. With Superseded Filtering (`exclude_superseded=True` — Default)
- **Retrieved Docs:** `['RBI_DL_2025 (active)', 'RBI_DL_2025 (active)', 'RBI_DL_2025 (active)', 'RBI_DL_2025 (active)', 'RBI_DL_2025 (active)']`
- **Answer:** 

---

## Query: What is the minimum cooling-off period required for digital loans, and are Digital Lending Apps required to be reported to a public RBI directory?

### 1. Without Superseded Filtering (`exclude_superseded=False`)
- **Retrieved Docs:** `['RBI_KFS_2024 (active)', 'RBI_DL_2025 (active)', 'RBI_DL_2022 (superseded)', 'RBI_DL_2025 (active)', 'RBI_DL_2022 (superseded)']`
- **Answer:** 

### 2. With Superseded Filtering (`exclude_superseded=True` — Default)
- **Retrieved Docs:** `['RBI_KFS_2024 (active)', 'RBI_DL_2025 (active)', 'RBI_DL_2025 (active)', 'RBI_DL_2025 (active)', 'RBI_DL_2025 (active)']`
- **Answer:** INSUFFICIENT_EVIDENCE: The provided regulatory documents do not contain sufficient information to answer this question.

---
