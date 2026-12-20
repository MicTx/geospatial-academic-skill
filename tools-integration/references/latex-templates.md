# LaTeX Templates

> Extracted from `../SKILL.md`. Loaded on demand when generating code or figures.

## Part 6: LaTeX Templates

### 6.1 Table Template

```latex
\begin{table}[htbp]
  \centering
  \caption{Data sources used in this study}
  \label{tab:data}
  \begin{tabular}{|l|c|c|c|p{3cm}|}
    \hline
    \textbf{Data Type} & \textbf{Source} & \textbf{Resolution} & \textbf{Period} & \textbf{Application} \\ \hline
    Landsat-8 & USGS & 30m & 2013-2023 & LST retrieval \\ \hline
    Sentinel-2 & ESA & 10m & 2015-2023 & Land cover \\ \hline
    MODIS & NASA & 500m & 2000-2023 & Temporal analysis \\ \hline
  \end{tabular}
\end{table}
```

### 6.2 Figure Reference Template

```latex
Figure \ref{fig:workflow} illustrates the methodology...

\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.8\textwidth]{figures/workflow.png}
  \caption{Overall methodology flowchart}
  \label{fig:workflow}
\end{figure}
```

---


