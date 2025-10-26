# SLER

SLER is a rule generator that automatically discovers new query rewrite rules for SQL query optimization, leveraging standardized rule enumeration and learning-to-rank techniques for enhanced efficiency and effectiveness.

## Publications

Yuan Zhang, Yuxing Chen, Yuekun Yu, Jingbin Huang, Rui Mao, Anqun Pan, Lixiong Zheng, Jianbin Qin. 2025. Efficient Query Rewrite Rule Discovery via Standardized Enumeration and Learning-to-Rank. (In submission to ICDE).

## CodeBase

This codebase includes the source code and testing scripts for the paper Efficient Query Rewrite Rule Discovery via Standardized Enumeration and Learning-to-Rank.
```
text
|-- click-to-run/    # Click-to-run scripts for SLER.
|-- lib/             # Required external library.
|-- learning/             # Learning to rank training and prediction code.
|-- common/          # Common utilities.
|-- sql/             # Data structures of SQL AST and query plan.
|-- stmt/            # Manager of queries from open-source applications.
|-- superopt/        # Core algorithm of SLER.
    |-- fragment/    # Plan template enumeration.
    |-- constraint/  # Constraint enumeration.
    |-- uexpr/       # U-expression.
    |-- logic/       # SMT-based verifier.
    |-- optimizer/   # Rewriter.
|-- sler_data/       # Data input/output directory.
    |-- schemas/     # Schemas of applications.
    |-- schemas_mssql/ # Schemas of applications for SQL Server.
    |-- sler.db      # SQLite DB storing persistent statistics.
```

## Environment Setup

### Requirements

- Ubuntu 20.04 (or below)  
- Java 17  
- Python 3.12.9
- Gradle 7.3.3  
- Z3 4.8.9 (SMT solver)  
- ANTLR 4.8 (for SQL AST tokenizer and parser)  
- Microsoft SQL Server 2019 (for evaluating rule usefulness)  

Z3 and ANTLR libraries are included in `lib/`. Follow the steps in `click-to-run/environment-setup.sh` to set up the environment.

## Compilation

```bash
bash gradle compileJava
```

## SLER Workflow

This section outlines the SLER workflow, including:

- Rule discovery with standardized enumeration
- Template filtering based on ranker model
- Rewriting queries using discovered rules  
- Evaluating rewritten queries  
- Training and predicting rule rankings using Python scripts  

The full procedure may take several days, primarily due to rule discovery.

### Discover Rules

SLER employs a standardized rule enumeration process to generate a non-redundant rule base, followed by a learning-to-rank model for rule prioritization.During template enumeration, you can choose whether to use template filtering to reduce the enumeration time.

#### Select Template Filter

Modify `EnumRule.java` to select whether to use template filtering

```java
int exitCode = process.waitFor();
if (exitCode != 0) {
    System.err.println("Python prediction failed with exit code " + exitCode + ". Command: " + pb.command());
    System.err.println("Full Python output: " + outputBuilder.toString().trim());
    throw new RuntimeException("Python prediction failed. See diagnostics above.");
}
System.out.println("Python prediction completed, scores in " + absOutputCsv + ". Log excerpt: " + outputBuilder.toString().trim().substring(0, 400) + "...");

// Load the scores and select Top
List<Pair<Pair<Fragment, Fragment>, Double>> scoredPairs = new ArrayList<>();
try (BufferedReader reader = Files.newBufferedReader(absOutputCsv)) {
    reader.readLine();  
    String line;
    while ((line = reader.readLine()) != null) {
        String[] fields = line.split(",");
        if (fields.length < 2) continue;
        int ruleId = Integer.parseInt(fields[0]);
        double score = Double.parseDouble(fields[1]);
        if (ruleId < allPairs.size()) {
            scoredPairs.add(Pair.of(allPairs.get(ruleId), score));
        }
    }
}
scoredPairs.sort((p1, p2) -> Double.compare(p2.getRight(), p1.getRight()));
List<Pair<Fragment, Fragment>> topPairs = scoredPairs.subList(0, Math.min(400, scoredPairs.size())).stream()
    .map(Pair::getLeft).collect(Collectors.toList());
double avgScore = scoredPairs.subList(0, Math.min(400, scoredPairs.size())).stream().mapToDouble(Pair::getRight).average().orElse(0);
```

#### Generating Standardized Rule Library

The process involves three steps:

1. **Generate Template Library**:

   Modify `EnumRule.java` to enumerate single templates instead of pairs:
   ```java
   // EnumRule.java
   // Change from selecting two templates in a nested loop
   final Fragment f0 = templates.get(i), f1 = templates.get(j);
   // To selecting a single template
   final Fragment f0 = templates.get(i), f1 = templates.get(i);
   ```

   Modify `ConstraintEnumerator.java` to interrupt after enumerating the simplest mapping:
   ```java
   // ConstraintEnumerator.java
   new EnumerationStage[] {
       sourceEnum,
       allright, // Returns equivalence upon encountering AllRight
       tableInstantiation,
       ...
   };
   ```

   Run:
   ```bash
   bash click-to-run/discover-rules.sh
   ```

   This generates all templates.

2. **Generate Candidate Standardized Rules**:

   Save the template library to `sler_data/rules/normalize`.  
   Use the Python script `learning/getNormalizeRules.py` to map templates and generate candidate standardized rules.

3. **Validate and Reduce Rules**:

   Validate candidate rules:
   ```bash
   bash click-to-run/verify-rules.sh
   ```

   Reduce validated rules:
   ```bash
   bash click-to-run/reduce-rules.sh
   ```

   Final standardized rules are stored in `sler_data/rules/normalize`.

#### Using Standardized Rules in Enumeration

To incorporate standardization in the enumeration process:

Add a normalization check stage in `ConstraintEnumerator.java`:
```java
// ConstraintEnumerator.java
new EnumerationStage[] {
    ...
    predInstantiation,
    normalize, // Normalization check
    mismatchedOutputBreaker,
    ...
};
```

The normalization stage reuses reduction code, invoking `mkRule` from `RuleNormalize` to build concrete rules, followed by `translateAsPlan` to construct actual queries. For efficiency, consider checking template standardization during selection.

Specify the standardized rule library path in `NormalizeRuleBank.java`. Debug using its main function.

Run:
```bash
bash click-to-run/discover-rules.sh
```
to enumerate rules using the standardized algorithm.

## Data Collection

Check `enum_log` files. If all reach 100% progress, enumeration is complete.

Run:
```bash
bash learning/collect_stat.py
```
to collect and analyze data, specifying the rule file name.  
Outputs are stored in `sler_data/rules/results`:

- Aggregated rule file: `*.txt`  
- `enum_log` folder  
- Comprehensive statistics: `stat.txt`

## Rule Discovery Commands

```bash
# Launch rule discovery
click-to-run/discover-rules.sh

# After completion
click-to-run/collect-rules.sh && click-to-run/reduce-rules.sh

# Check progress
click-to-run/show-progress.sh

# Terminate processes
click-to-run/stop-discovery.sh
```

Discovered rules are stored in `sler_data/enumeration/run_*/success.txt` (* is a timestamp).  
Aggregated and reduced rules are in `sler_data/rules/rules.txt`.  
Multi-process is used due to Z3’s high inter-thread lock contention.  
Pre-enumerated rules are provided in `sler_data/prepared/rules.txt`.

## Rewrite Queries Using Discovered Rules

```bash
bash click-to-run/rewrite-queries.sh [-R <path/to/rules>]
```

- `-R`: Path to rule file, rooted by `sler_data/`. Default: `sler_data/rules/rules.txt` or `sler_data/prepared/rules.txt`.  
Rewritten queries are in `sler_data/rewrite/result/1_query.tsv`.  
Used rules are in `sler_data/rewrite/result/1_rules.tsv`.

## Evaluate the Rewritings

```bash
# Prepare workload
bash click-to-run/prepare-workload.sh -tag base

# Estimate cost
bash click-to-run/estimate-cost.sh

# Profile performance
bash click-to-run/prepare-workload.sh [-tag <workload_type>]
bash click-to-run/profile-cost.sh [-tag <workload_type>]
```

`prepare-workload.sh` creates databases, schemas, and imports data to SQL Server. Dumped data is in `sler_data/dump/`.  
`estimate-cost.sh` selects queries with minimal cost, storing results in `sler_data/rewrite/result/2_query.tsv` and rules in `sler_data/rewrite/result/2_trace.tsv`.  
`profile-cost.sh` evaluates optimized queries, with outputs in `sler_data/profile/result/{workload_type}`.

Adjust database connection parameters in:

- `click-to-run/make-db.sh` (lines 8–11)  
- `click-to-run/generate-date.sh` (lines 71–74)  
- `common/src/main/java/sler/common/datasource/DbSupport.java` (line 58, `sqlserverProps` function).

## Workload Types

| Workload Type | # of Rows | Data Distribution |
|---------------|-----------|-------------------|
| base          | 10k       | Uniform           |
| zipf          | 10k       | Zipfian           |
| large         | 1M        | Uniform           |
| large_zipf    | 1M        | Zipfian           |

**Example for zipf workload**:
```bash
bash click-to-run/prepare-workload.sh -tag zipf
bash click-to-run/profile-cost.sh -tag zipf
```

## Train and Predict Rule Rankings

SLER uses a learning-to-rank model (LambdaMART) to prioritize rules based on effectiveness.

### Training the Model

Run:
```bash
bash learning/train.py
```

This script processes the feature vectors (e.g., L2 Distance, Cosine Similarity) extracted from rules, as described in the paper, and trains a LambdaMART model using LightGBM.  
The trained model is saved for use in prediction.

### Predicting Rule Rankings

Run:
```bash
bash learning/predict.py
```

This script applies the trained model to rank rules based on their predicted effectiveness.  
Input: Rule feature vectors from `sler_data/rules/`.  
Output: Ranked rules, stored in `sler_data/rules/ranked_rules.txt`.

## View Results

```bash
bash click-to-run/view-all.sh
```

Outputs are in `sler_data/viewall/result/`:

- `optimizationInfo.tsv`: Effective rewritten queries  
- `usefulRules.tsv`: Rules used in effective rewrites
