import os
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak

def create_sample_academic_pdf_2(output_path: str):
    """Generate a second realistic academic paper PDF for multi-paper comparison and gap analysis."""
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(output_path, pagesize=letter, rightMargin=50, leftMargin=50, topMargin=50, bottomMargin=50)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle('T', fontName='Helvetica-Bold', fontSize=18, leading=22, alignment=1)
    authors_style = ParagraphStyle('A', fontName='Helvetica', fontSize=10, leading=14, alignment=1)
    h1_style = ParagraphStyle('H1', fontName='Helvetica-Bold', fontSize=12, leading=16, spaceBefore=12, spaceAfter=6)
    body_style = ParagraphStyle('B', fontName='Helvetica', fontSize=10, leading=14, spaceAfter=6)
    italic_style = ParagraphStyle('I', fontName='Helvetica-Oblique', fontSize=9, leading=13)

    story = []
    # Title & Authors
    story.append(Paragraph("Graph Convolutional Networks for Biomedical Knowledge Discovery", title_style))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Marcus Vance, Priya Sharma, David K. Miller<br/>Institute of Bioinformatics and Machine Intelligence<br/>Published in 2023 ACM Conference on Bioinformatics • DOI: 10.1145/3534678.353912", authors_style))
    story.append(Spacer(1, 15))

    # Abstract
    story.append(Paragraph("<b>ABSTRACT</b>", h1_style))
    abs_text = (
        "Knowledge graphs encapsulate complex biomedical interactions but struggle with inductive link prediction on sparse networks. "
        "In this work, we propose Bio-GCN, a relational graph convolutional network that incorporates attention-guided message passing. "
        "Evaluated on the Cora citation benchmark and the PubMed molecular network, our model demonstrates an accuracy of 84.7% "
        "and an F1-score of 86.1%, outperforming conventional random forest and baseline GCN baselines. "
        "However, our methodology suffers from excessive GPU memory consumption on dense graphs, and real-world clinical validation "
        "remains an unaddressed challenge. Future research will explore federated graph learning protocols."
    )
    story.append(Paragraph(abs_text, body_style))
    story.append(Paragraph("<b>Keywords:</b> Graph Neural Networks, Knowledge Discovery, Biomedical Networks, Relational Embeddings, Machine Learning", italic_style))
    story.append(Spacer(1, 15))

    # Introduction
    story.append(Paragraph("1. INTRODUCTION", h1_style))
    intro_text = (
        "Biomedical data exhibits non-Euclidean geometric topology that traditional convolutional neural networks cannot model effectively. "
        "The problem of relation prediction between proteins and drug targets requires scalable graph architectures. "
        "This study aims to develop a relational message-passing framework capable of dynamic edge weighting across heterogenous biological nodes."
    )
    story.append(Paragraph(intro_text, body_style))
    story.append(PageBreak())

    # Methodology
    story.append(Paragraph("2. METHODOLOGY", h1_style))
    method_text = (
        "We formalize the biomedical network as a directed multigraph G = (V, E, R). "
        "Our Bio-GCN architecture applies spatial graph convolutions parameterized by relation-specific transformation matrices. "
        "Layer-wise node embeddings are optimized using the Adam optimizer with a cross-entropy loss and cosine annealing schedule."
    )
    story.append(Paragraph(method_text, body_style))
    story.append(Spacer(1, 10))

    # Results
    story.append(Paragraph("3. EXPERIMENTAL RESULTS", h1_style))
    results_text = (
        "Experiments conducted on the PubMed and Cora datasets indicate that Bio-GCN achieves statistically significant improvements. "
        "We observed that attention weights correlate directly with biological affinity scores. "
        "Bio-GCN achieved an ROC-AUC of 92.5%, surpassing standard graph attention networks (GAT) by 2.4%."
    )
    story.append(Paragraph(results_text, body_style))
    story.append(PageBreak())

    # Limitations
    story.append(Paragraph("4. LIMITATIONS AND FUTURE DIRECTIONS", h1_style))
    lim_text = (
        "Our framework has several notable limitations. "
        "First, training Bio-GCN requires high computational overhead as neighborhood expansion scales exponentially with graph depth. "
        "Second, out-of-distribution generalization is limited when unseen drug categories are evaluated. "
        "In the future, we plan to implement sub-graph sampling to mitigate memory constraints."
    )
    story.append(Paragraph(lim_text, body_style))
    story.append(Spacer(1, 15))

    # References
    story.append(Paragraph("REFERENCES", h1_style))
    refs = [
        "[1] Kipf and Welling, 'Semi-Supervised Classification with Graph Convolutional Networks', ICLR 2017.",
        "[2] Velickovic et al., 'Graph Attention Networks', ICLR 2018.",
        "[3] Hamilton et al., 'Inductive Representation Learning on Large Graphs', NeurIPS 2017."
    ]
    for r in refs:
        story.append(Paragraph(r, body_style))

    doc.build(story)

if __name__ == "__main__":
    sample_path = str(Path(__file__).parent / "data" / "sample_paper_2.pdf")
    create_sample_academic_pdf_2(sample_path)
    print(f"Generated sample academic PDF 2 at {sample_path}")
