# SAHAARA integration

## What changed

The three supplied notebooks are included exactly as uploaded under notebooks/.
Their original SHA-256 hashes are included in original_notebook_sha256.json.
None of those files has been edited.

The new app.py reads the interface notebook, connects the two reserved
placeholder areas in memory, and executes the existing Streamlit interface.
All its other original Python, CSS, themes, navigation, animations, pages,
Ground Reset, Daily Check-In and Comfort Corner are retained.

The new notebook_adapter.py connects the existing model functions directly:
- The final 20 ADOSS questions, 13 supplementary questions, original
  response mappings, scoring, supplementary indicator and feedback.
- The optional original DistilBERT feature-extraction and hybrid feature
  pipeline, after a completed assessment.
- The unchanged Qwen/Qwen2.5-3B-Instruct model loading cell, system prompt,
  chatbot function, generation settings and 12-message context behaviour.

The new integration.py converts the notebook widgets into Streamlit controls.
This is a separate presentation layer. The model code has not been rewritten.

The Random Forest classifier in the stress-model notebook is not fitted.
No validated target labels were collected in that notebook. Accordingly,
the website displays the original assessment score and feedback, not a new
classifier prediction or stress diagnosis. Optional reflection produces
feature metadata, not a stress category.

The integration uses the final interactive assessment's 33 required
questions, with explicit selection rather than silently defaulting answers.
The reset control and chat clear control affect only the browser session.
The supplied research dataset and notebook outputs are never modified.

## Run on Google Colab (recommended)

1. Download SAHAARA_Integrated_Website.zip and SAHAARA_Launch_Colab.ipynb.
2. Open the launch notebook in Google Colab.
3. Select Runtime > Change runtime type > GPU (a T4 or suitable GPU).
4. Run the first three code cells in order, uploading the ZIP when prompted.
5. Use the fourth code cell to try opening the website through Colab's port
   viewer. The optional last cell starts a public temporary Cloudflare URL
   only if you explicitly run it and cloudflared is available (or can be
   downloaded). Use invented test data only if using a public tunnel.
6. Open Stress Assessment or click the existing floating chat bubble. The
   first chatbot or reflection request may take time while the corresponding
   Hugging Face model is downloaded and loaded.

The launcher uses port 8502 so it can coexist with an earlier Streamlit
development server on port 8501.

## Run locally

Extract this ZIP, open a terminal in the SAHAARA directory, and run:

    python -m venv .venv

Activate the environment:

    Windows PowerShell: .venv\Scripts\Activate.ps1
    macOS/Linux: source .venv/bin/activate

Then run:

    python -m pip install -r requirements.txt
    python -m streamlit run app.py --server.address 127.0.0.1

Open http://localhost:8501 in your browser. A compatible GPU is recommended
for the original chat model, and first use requires internet/model-cache
access. The structured assessment does not require a model download.

## Verify the integration

    python -m unittest -v test_integration.py

The included tests verify:
- Every original notebook matches its SHA-256 hash.
- The assembled interface compiles and only the reserved placeholders change.
- There are exactly 20 ADOSS and 13 supplementary questions.
- The original ADOSS test cases give 6, 22, 38 and 54.
- Original feedback and supplementary scoring are invoked.
- The actual original chat function maintains independent conversation
  histories when called with a mocked tokenizer and model.

The tests were run successfully before packaging. The original notebooks and
Python code were checked, but a complete browser/GPU inference test was not
possible in the build environment because Streamlit and model dependencies
were unavailable. This is a research prototype, not an audited, production
mental-health service. A public deployment needs access controls, privacy
review, clinical/safety validation and a real inference test.

## Animated version

Run enhanced_app.py rather than app.py to enable the additional motion layer.
The original app and all three source notebooks are unchanged. Use the
optional browser-local background player in the sidebar to choose a permitted
MP3 or WAV. The audio remains in the browser, starts paused, and is not uploaded
to SAHAARA. Playback may reset on a browser refresh or a component remount.
A generated soundtrack was not available for embedding, so no track is bundled.
Reduce animations with the sidebar toggle. Browser reduced-motion preferences
are also supported. The ADOSS progress indicator counts actual selected answers.
