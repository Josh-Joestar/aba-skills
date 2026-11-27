# RapidMiner operators: ports and key parameters (verified)

Every row comes from a process that ran on Altair AI Studio 2026.0.5 (the processes behind `VERIFIED_CLASSES` in `rapidminer.py`).
Use it with `rm.op(class, name, body)` and `rm.wire(a, out_port, b, in_port)`: the class goes in `rm.op`, the port names in `rm.wire`,
the parameters as `<parameter key="..." value="..."/>` in the body. Ports listed are the ones those processes connected;
an operator may have more. Values are examples from one process; `<path>` marks a file path.

| Class | GUI name | Input ports | Output ports | Key parameters (example value) |
|---|---|---|---|---|
| `aggregate` | Aggregate | `example set input` | `example set output` | `attribute_filter_type` = value_type<br>`default_aggregation_function` = average<br>`group_by_attributes` = cluster<br>list `aggregation_attributes`: resp → count |
| `append` | Append | `example set 1`, `example set 2`, `example set 3`, `example set 4`, `example set 5`, `example set 6` | `merged set` | — |
| `apply_model` | Apply Model | `model`, `unlabelled data` | `labelled data` | — |
| `apply_threshold` | Apply Threshold | `example set`, `threshold` | `example set` | — |
| `blending:generate_columns` | Generate Columns | `table input` | `table output` | `keep_all_columns` = true<br>`default_time_zone` = America/New_York<br>list `function_descriptions`: Text → Title + " " + Content |
| `blending:pivot` | Pivot | `input` | `output` | `group_by_attributes` = K<br>`column_grouping_attribute` = Criterion<br>`use_default_aggregation` = false<br>`default_aggregation_function` = first<br>list `aggregation_attributes`: Value → first |
| `blending:rename` | Rename | `example set input` | `example set output` | list `rename attributes`: first(Value)_Avg. within centroid distan |
| `blending:select_attributes` | Select Attributes | `example set input` | `example set output` | `type` = include attributes<br>`attribute_filter_type` = a subset<br>`select_subset` = CustomerID, Annual Income (k$), Spending |
| `blending:set_role` | Set Role | `example set input` | `example set output` | list `set_roles`: CustomerID → id |
| `blending:sort` | Sort | `example set input` | `example set output` | list `sort_by`: K → ascending |
| `blending:split_data` | Split Data | `example set` | `partition 1`, `partition 2` | `sampling_type` = stratified sampling<br>`use_local_random_seed` = true<br>`local_random_seed` = 1992 |
| `cluster_distance_performance` | Cluster Distance Performance | `cluster model`, `example set` | `cluster model`, `example set`, `performance` | `main_criterion` = Avg. within centroid distance<br>`normalize` = false<br>`maximize` = true |
| `concurrency:join` | Join | `left`, `right` | `join` | `join_type` = inner<br>`use_id_attribute_as_key` = true<br>list `key_attributes`: word → word |
| `concurrency:k_means` | k-Means | `example set` | `cluster model`, `clustered set` | `k` = 6<br>`max_runs` = 10<br>`numerical_measure` = EuclideanDistance<br>`use_local_random_seed` = true<br>`local_random_seed` = 1992 |
| `concurrency:optimize_parameters_grid` | Optimize Parameters (Grid) | `input 1` | `performance` | `error_handling` = fail on error<br>`log_performance` = true<br>`log_all_criteria` = false<br>`synchronize` = false<br>`enable_parallel_execution` = true<br>list `parameters`: Clustering (4).k → [3;8;7;linear] |
| `concurrency:parallel_decision_tree` | Decision Tree | `training set` | `model` | `criterion` = gini_index<br>`maximal_depth` = 5<br>`apply_pruning` = false<br>`apply_prepruning` = true<br>`minimal_gain` = 0.0001<br>`minimal_leaf_size` = 30 |
| `correlation_matrix` | Correlation Matrix | `example set` | `matrix` | `create_weights` = false<br>`normalize_weights` = true<br>`squared_correlation` = false |
| `create_threshold` | Create Threshold | — | `output` | `threshold` = 0.5<br>`first_class` = No<br>`second_class` = Yes |
| `filter_examples` | Filter Examples | `example set input` | `example set output` | `condition_class` = custom_filters<br>`invert_filter` = false<br>list `filters_list`: filters_entry_key → Criterion.does_not_c |
| `generate_attributes` | Generate Attributes | `example set input` | `example set output` | `keep_all` = true<br>list `function_descriptions`: resp → if(Responded=="Yes",1,0) |
| `generate_id` | Generate ID | — | — | `create_nominal_ids` = false<br>`offset` = 0 |
| `h2o:logistic_regression` | Logistic Regression (H2O) | `training set` | `model` | `solver` = AUTO<br>`reproducible` = true<br>`use_regularization` = false<br>`lambda_search` = false |
| `model_simulator:cluster_model_visualizer` | Cluster Model Visualizer | `clustered data`, `model` | `model output`, `visualizer output` | — |
| `model_simulator:one_hot_encoding` | One Hot Encoding | `example set input` | `example set output` | `attribute_filter_type` = single<br>`attribute` = Gender |
| `multiply` | Multiply | `input` | `output 1`, `output 2`, `output 3`, `output 4`, `output 5`, `output 6`, `output 7`, `output 8` | — |
| `nominal_to_text` | Nominal to Text | `example set input` | `example set output` | `attribute` = Text<br>`attributes` = All_Comments/OE1_Reason_For_Score |
| `normalize` | Normalize | `example set input` | `example set output`, `preprocessing model` | `attribute_filter_type` = all<br>`value_type` = numeric<br>`method` = Z-transformation |
| `operator_toolbox:extract_sentiment` | Extract Sentiment | `exa` | `exa` | `model` = vader<br>`text_attribute` = Text<br>list `additional_words`: toxic → -0.8 |
| `performance_binominal_classification` | Performance (Binominal Classification) | `labelled data` | `performance` | `manually_set_positive_class` = true<br>`positive_class` = Yes<br>`main_criterion` = first |
| `performance_classification` | Performance (Classification) | `labelled data` | `example set`, `performance` | `main_criterion` = first |
| `performance_to_data` | Performance to Data | `performance vector` | `example set`, `performance vector` | — |
| `read_csv` | Read CSV | — | `output` | `csv_file` = <path> |
| `replace` | Replace | `example set input` | `example set output` | `attribute` = All_Comments<br>`replace_what` = (?i)wi-fi<br>`replace_by` = wifi |
| `retrieve` | Retrieve | — | `output` | `repository_entry` = <path> |
| `select_attributes` | select_attributes | `example set input` | `example set output` | `attribute_filter_type` = subset<br>`attributes` = RATING/Score/Score_Bounded/Score_per_Tok<br>`use_except_expression` = false<br>`value_type` = attribute_value<br>`use_value_type_exception` = false<br>`except_value_type` = time |
| `set_role` | set_role | `example set input` | `example set output` | `attribute_name` = Rating_Group<br>`target_role` = label<br>list `set_additional_roles`: Sentiment_Label → prediction |
| `sort` | sort | `example set input` | `example set output` | `attribute_name` = total<br>`sorting_direction` = decreasing |
| `subprocess` | Subprocess | `in 1` | `out 1`, `out 2`, `out 3` | — |
| `text:filter_by_length` | Filter Tokens (by Length) | `document` | `document` | `min_chars` = 3<br>`max_chars` = 25 |
| `text:filter_stopwords_dictionary` | Filter Stopwords (Dictionary) | `document` | `document` | `file` = <path> |
| `text:filter_stopwords_english` | Filter Stopwords (English) | `document` | `document` | — |
| `text:generate_n_grams_terms` | Generate n-Grams (Terms) | `document` | `document` | `max_length` = 2 |
| `text:process_document_from_data` | Process Documents from Data | `example set` | `word list` | `vector_creation` = TF-IDF<br>`keep_text` = false<br>`prune_method` = none<br>`prune_below_absolute` = 2 |
| `text:stem_porter` | Stem (Porter) | `document` | `document` | — |
| `text:tokenize` | Tokenize | `document` | `document` | `mode` = non letters |
| `text:transform_cases` | Transform Cases | `document` | `document` | `transform_to` = lower case |
| `text:wordlist_to_data` | WordList to Data | `word list` | `example set` | — |
| `transpose` | Transpose | `example set input` | `example set output` | — |
| `web:read_rss` | Read RSS Feed | — | `output` | `url` = https://feeds.bbci.co.uk/news/entertainm |
| `write_csv` | Write CSV | `input` | `through` | `csv_file` = <path> |

Lists (e.g. `set_roles` in Set Role) are written as `<list key="set_roles"><parameter key="CustomerID" value="id"/></list>`.
