import { useMemo, useState } from 'react';

const API_URL = 'http://localhost:8000/api/video-arrival';

export default function App() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [response, setResponse] = useState(null);

  const statusText = useMemo(() => {
    if (loading) return 'Processing video...';
    if (error) return `Error: ${error}`;
    if (response) return 'Completed successfully';
    return 'Idle';
  }, [loading, error, response]);

  async function onSubmit(event) {
    event.preventDefault();
    if (!file) {
      setError('Please choose a video file');
      return;
    }

    setLoading(true);
    setError('');
    setResponse(null);

    try {
      const form = new FormData();
      form.append('video_file', file);
      form.append('mime_type', file.type || 'video/mp4');

      const res = await fetch(API_URL, {
        method: 'POST',
        body: form,
      });

      const data = await res.json();
      if (!res.ok) {
        throw new Error(data?.detail || 'Upload failed');
      }

      setResponse(data);
    } catch (err) {
      setError(err.message || 'Unknown error');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page">
      <div className="halo" />
      <main className="panel">
        <h1>CivicSight Video Arrival Intelligence Pipeline</h1>
        <p className="sub">Upload a local video and run the full LangGraph skill pipeline.</p>

        <form onSubmit={onSubmit} className="form">
          <input
            type="file"
            accept="video/*"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
          />
          <button type="submit" disabled={loading}>
            {loading ? 'Processing...' : 'Upload and Process'}
          </button>
        </form>

        <p className="status">Status: {statusText}</p>

        <section className="grid">
          <article>
            <h2>Transcript Output</h2>
            <pre>{response?.OUTPUT || 'No transcript yet.'}</pre>
          </article>
          <article>
            <h2>Summary</h2>
            <pre>{response?.summary || 'No summary yet.'}</pre>
          </article>
        </section>

        <section className="grid">
          <article>
            <h2>Key Entities</h2>
            <pre>{JSON.stringify(response?.key_entities || [], null, 2)}</pre>
          </article>
          <article>
            <h2>Timestamps</h2>
            <pre>{JSON.stringify(response?.timestamps || [], null, 2)}</pre>
          </article>
        </section>

        <section>
          <h2>State Annotation Trace</h2>
          <pre>{JSON.stringify(response?.state_annotations || [], null, 2)}</pre>
        </section>

        <section>
          <h2>Metadata</h2>
          <pre>{JSON.stringify(response?.metadata || {}, null, 2)}</pre>
        </section>
      </main>
    </div>
  );
}
