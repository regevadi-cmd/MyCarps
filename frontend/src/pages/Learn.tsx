import { useEffect, useState } from "react";
import { apiGet, apiPost } from "../api/client";
import SectionHeader from "../components/SectionHeader";

interface LessonMeta {
  id: string;
  title: string;
  summary: string;
}

interface LessonStep {
  id: string;
  text: string;
  choices: string[];
  answer: string;
  explanation: string;
}

export default function Learn() {
  const [lessons, setLessons] = useState<LessonMeta[]>([]);
  const [activeLesson, setActiveLesson] = useState<LessonMeta | null>(null);
  const [currentStep, setCurrentStep] = useState<LessonStep | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [done, setDone] = useState(false);

  useEffect(() => {
    apiGet<{ lessons: LessonMeta[] }>("/api/learn/lessons").then((data) => {
      setLessons(data.lessons);
      setActiveLesson(data.lessons[0] ?? null);
    });
  }, []);

  useEffect(() => {
    if (!activeLesson) return;
    apiPost<any>("/api/learn/run", { lesson_id: activeLesson.id }).then((data) => {
      setCurrentStep(data.step);
      setFeedback(null);
      setDone(false);
    });
  }, [activeLesson]);

  const submitChoice = async (choice: string) => {
    if (!activeLesson || !currentStep) return;
    const data = await apiPost<any>("/api/learn/run", {
      lesson_id: activeLesson.id,
      step_id: currentStep.id,
      user_choice: choice
    });
    setFeedback(data.is_correct ? "Correct" : "Not quite");
    if (data.done) {
      setDone(true);
    } else if (data.next_step_id) {
      const next = await apiPost<any>("/api/learn/run", {
        lesson_id: activeLesson.id,
        step_id: data.next_step_id
      });
      setCurrentStep(next.step);
    }
  };

  return (
    <div className="space-y-8">
      <div className="card p-6">
        <SectionHeader title="Learn Craps" subtitle="Interactive lessons with instant feedback" />
        <div className="flex flex-wrap gap-2">
          {lessons.map((lesson) => (
            <button
              key={lesson.id}
              className={`btn ${activeLesson?.id === lesson.id ? "btn-primary" : "btn-secondary"}`}
              onClick={() => setActiveLesson(lesson)}
            >
              {lesson.title}
            </button>
          ))}
        </div>
      </div>

      <div className="card p-6">
        {activeLesson && currentStep ? (
          <div className="space-y-4">
            <div>
              <p className="text-xs uppercase tracking-[0.3em] text-emerald-200">{activeLesson.title}</p>
              <h2 className="mt-2 text-xl font-semibold">{currentStep.text}</h2>
            </div>
            <div className="grid gap-3 md:grid-cols-3">
              {currentStep.choices.map((choice) => (
                <button key={choice} className="btn btn-secondary" onClick={() => submitChoice(choice)}>
                  {choice}
                </button>
              ))}
            </div>
            {feedback && (
              <div className="rounded-xl border border-white/10 bg-white/5 p-4 text-sm">
                <p className="font-semibold">{feedback}</p>
                <p className="mt-2 text-slate-300">{currentStep.explanation}</p>
              </div>
            )}
            {done && <p className="text-sm text-emerald-200">Lesson complete. Pick another lesson.</p>}
          </div>
        ) : (
          <p className="text-sm text-slate-400">Loading lessons...</p>
        )}
      </div>
    </div>
  );
}
