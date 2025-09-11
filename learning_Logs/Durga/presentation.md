\documentclass{beamer}
\usepackage{graphicx}
\usepackage{geometry}

% Theme and Color
\usetheme{Madrid}
\usecolortheme{beaver}

% Title Information
\title[Bus Route Optimization]{Bus Route Optimization: A VRP Case Study}
\author{Durga's Learning Log Summary}
\institute{Gemini CLI}
\date{\today}

\begin{document}

% Title Frame
\begin{frame}
  \titlepage
\end{frame}

% Slide 1: The Strategic Problem & The Goal
\begin{frame}
  \frametitle{Slide 1: The Strategic Problem & The Goal}
  \begin{itemize}
    \item \textbf{The Problem:} We are solving a \textbf{Vehicle Routing Problem (VRP)}. Given stops, demands, and buses, what is the most efficient long-term route plan?
    \pause
    \item \textbf{Why Optimize?} This is a strategic planning tool.
      \begin{itemize}
        \item \textit{Long-Term Impact:} Small inefficiencies multiply over a school year, leading to significant costs.
        \item \textit{Complexity:} Manual optimization is impossible due to the astronomical number of possible route combinations.
      \end{itemize}
    \pause
    \item \textbf{Our Goal:} A dual objective to achieve both:
      \begin{itemize}
        \item Fleet Efficiency (\textit{Minimize total travel time})
        \item Student Fairness (\textit{Minimize the longest single route})
      \end{itemize}
    \pause
    \item \textbf{The Tool:} We used \textbf{Google OR-Tools}, a powerful open-source VRP solver.
  \end{itemize}
\end{frame}

% Slide 2: The Solution: A Declarative Model
\begin{frame}
  \frametitle{Slide 2: The Solution: A Declarative Model}
  \begin{itemize}
    \item \textbf{The Declarative Approach:} With OR-Tools, we don't code the \textit{how}, we define the \textit{what}.
      \begin{itemize}
        \item \textbf{Inputs:} A JSON file with Stops, Demands, Capacities, and a Time Matrix.
        \item \textbf{Constraints (Rules):} Bus Capacity, Time Windows, Depot locations.
        \item \textbf{Objectives (Goals):} Minimize total time and balance routes.
      \end{itemize}
    \pause
    \item \textbf{Why OR-Tools is the Right Fit:}
      \begin{itemize}
        \item Natively handles the project's complex, layered constraints.
        \item Directly supports our dual objective of efficiency and fairness.
        \item It is a mature, scalable, and industry-tested library.
      \end{itemize}
    \pause
    \item \textbf{Our Implementation:} The \texttt{durga_solver.py} script acts as the interface to this powerful engine.
  \end{itemize}
\end{frame}

% Slide 3: The Process & Key Challenges
\begin{frame}
  \frametitle{Slide 3: The Process & Key Challenges}
  \begin{itemize}
    \item \textbf{Our Process:}
      \begin{enumerate}
        \item \textbf{Data Modeling:} Created a realistic JSON scenario (\texttt{milp_return_scenario.json}) from raw project data.
        \item \textbf{Execution:} Ran \texttt{durga_solver.py} to find a solution.
        \item \textbf{Debugging:} Diagnosed and resolved multiple environment and data-related errors.
      \end{enumerate}
    \pause
    \item \textbf{Key Challenge: Overly-Constrained Data}
      \begin{itemize}
        \item \textbf{Problem:} The solver initially returned \texttt{No solution found!}.
        \item \textbf{Diagnosis:} The rules (Time Windows + a restrictive Time Matrix) were mathematically impossible to satisfy together.
        \item \textbf{Lesson:} This highlights a critical point from the rationale: solution quality is \textbf{entirely dependent on the accuracy and feasibility} of the input data.
      \end{itemize}
  \end{itemize}
\end{frame}

% Slide 4: The Result & Next Steps
\begin{frame}[fragile]
  \frametitle{Slide 4: The Result & Next Steps}
  \begin{itemize}
    \item \textbf{The Result:} An optimized \texttt{routes.json} file detailing the exact, most efficient route for each bus.
    \pause
    \item \textbf{Example Snippet from the Solution:}
      \begin{verbatim}
{
  "vehicle_id": 0,
  "total_load": 53,
  "stops": [
    { "stop_name": "Kukatpally", 
      "students_picked_up": 4 },
    { "stop_name": "Moti Nagar", 
      "students_picked_up": 1 },
    ...
  ]
}
      \end{verbatim}
    \pause
    \item \textbf{Conclusion:} This output provides an actionable, data-driven plan. It is the core deliverable of the backend system.
    \pause
    \item \textbf{Next Steps:}
      \begin{itemize}
        \item Refine the Time Matrix and Time Window data to make more complex scenarios solvable.
        \item Perform parameter tuning on the solver (e.g., metaheuristics, time limits) to further improve solution quality.
      \end{itemize}
  \end{itemize}
\end{frame}

\end{document}