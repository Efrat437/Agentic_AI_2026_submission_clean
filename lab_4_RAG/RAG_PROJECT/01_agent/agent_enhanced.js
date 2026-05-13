/**
 * agent_enhanced.js
 * Demonstration of enhanced RAG with:
 * - Hybrid BM25 + semantic search
 * - Cross-encoder reranking
 * - LLaMA parser (optional)
 * - Rich metadata display (headlines, chunks, images)
 */

import "dotenv/config";
import { buildQAuthRAG, queryRAG, formatResults } from "../02_scripts/rag_process_enhanced.js";
import path from "path";
import { fileURLToPath } from "url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const PDF_PATH = path.join(__dirname, "../03_data", "the-modern-guide-to-oauth.pdf");

async function main() {
  console.log("╔════════════════════════════════════════════════════════╗");
  console.log("║  Enhanced RAG Pipeline Demonstration                   ║");
  console.log("║  Features: Hybrid Search + Reranking + Rich Metadata   ║");
  console.log("╚════════════════════════════════════════════════════════╝\n");

  try {
    // Initialize RAG pipeline with all features
    const ragData = await buildQAuthRAG({
      pdfPath: PDF_PATH,
      useHybrid: true,      // ✅ Hybrid BM25 + semantic
      useLLaMA: true,       // ✅ Try LLaMA parser
      useReranking: true,   // ✅ Cross-encoder reranking
      useStreaming: true,   // ✅ Stream large PDFs
      topK: 5
    });

    const testQueries = [
      "What is PKCE and why is it important?",
      "How do refresh tokens work in OAuth?",
      "Explain the authorization code flow",
      "Can you describe OAuth 2.0 streams?",
      "Show me information about scopes"
    ];

    for (const query of testQueries) {
      console.log("\n" + "═".repeat(70));
      console.log(`📝 Query: "${query}"`);
      console.log("═".repeat(70));

      // Run hybrid search with reranking
      const results = await queryRAG(ragData, query, 5);

      if (results.length === 0) {
        console.log("⚠️  No results found\n");
        continue;
      }

      // Display formatted results
      const formatted = formatResults(results, true);

      for (const result of formatted) {
        console.log(`\n[${result.rank}⭐] ${result.heading}`);
        console.log(`    Score: ${result.score} ${result.bm25Score ? `(BM25: ${result.bm25Score}, Semantic: ${result.semanticScore})` : ""}`);
        console.log(`    ${result.text}`);
        
        if (result.hasImages && result.relatedImages.length > 0) {
          console.log(`    🖼️  Images: ${result.relatedImages.join(", ")}`);
        }
        
        console.log(`    Metadata: page=${result.fullMetadata.page}, chunk=${result.fullMetadata.chunkIndex}`);
      }

      console.log("\n" + "─".repeat(70));
      console.log("📊 Scores breakdown:");
      console.log("   • Semantic Score: Vector similarity (0-1)");
      console.log("   • BM25 Score: Keyword matching (0-∞)");
      console.log("   • Combined Score: Weighted hybrid score");
    }

    console.log("\n" + "═".repeat(70));
    console.log("✅ Enhanced RAG demonstration complete!\n");
    console.log("📌 Features demonstrated:");
    console.log("   ✓ Hybrid BM25 + semantic search");
    console.log("   ✓ Cross-encoder reranking");
    console.log("   ✓ Rich metadata (headlines, images, chunks)");
    console.log("   ✓ LLaMA parser integration (with fallback)");
    console.log("   ✓ Multiple result scoring metrics");
    console.log("═".repeat(70) + "\n");

  } catch (err) {
    console.error("❌ Error:", err.message);
    process.exit(1);
  }
}

main();
