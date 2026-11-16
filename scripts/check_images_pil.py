from PIL import Image

paths = [
    'docs/diagrams/01_system_architecture.png',
    'docs/diagrams/02_interview_workflow.png',
    'ml/eda/plots/feature_correlation_heatmap.png',
    'ml/eda/plots/target_distribution.png',
    'ml/eda/plots/semantic_similarity_distribution.png',
    'ml/evaluation/confusion_matrices/confusion_matrix_decision_tree_test.png',
    'ml/evaluation/confusion_matrices/confusion_matrix_svm_classifier_test.png',
    'ml/evaluation/roc_curves/comparative_roc_test_experiment_a_(full_features).png',
    'ml/evaluation/precision_recall_curves/comparative_pr_test_experiment_b_(feature_ablation).png',
    'docs/diagrams/03_ml_training_pipeline.png',
    'docs/diagrams/04_ml_prediction_workflow.png',
    'docs/diagrams/05_use_case_diagram.png',
    'docs/diagrams/06_database_er_diagram.png',
    'docs/diagrams/07_sequence_diagram.png',
    'ml/clustering/plots/elbow_curve.png',
    'ml/clustering/plots/pca_cluster_visualization.png',
]

for p in paths:
    im = Image.open(p)
    print(f"{p}: size={im.size}, dpi={im.info.get('dpi', 'None')}")
