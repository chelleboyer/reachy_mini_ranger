# Road Ranger Assistant - Product Requirements Document

**Author:** Michelle  
**Date:** 2025-11-23  
**Version:** 1.0

---

## Executive Summary

The **Road Ranger Assistant** transforms the Reachy Mini conversation app into a personalized bilingual desk companion that recognizes faces, remembers people, detects Road Ranger branding, and engages in authentic truckstop-themed conversations. This brownfield project builds on existing YOLO face tracking, SmolVLM2 vision processing, and OpenAI realtime conversation infrastructure to create meaningful human-robot social interactions.

The product enables Reachy Mini to greet returning visitors by name, switch between English and Spanish based on stored preferences or on-demand requests, detect Road Ranger logos in the environment, and engage in contextual "shop talk" - creating the compelling moment when someone walks up and Reachy immediately personalizes the interaction.

### What Makes This Special

**The compelling moment:** Someone approaches the desk, and Reachy recognizes them, greets them by name in their preferred language, and jumps straight into natural conversation about their interests - making every interaction feel personal and authentic. This transforms a general-purpose conversation robot into a relationship-building companion that remembers you.

---

## Project Classification

**Technical Type:** CLI Application / Robotics Software (brownfield enhancement)  
**Domain:** Robotics / Social Interaction / Hospitality  
**Complexity:** Medium

This is a **brownfield transformation** of an existing mature robotics conversation application. The project leverages substantial existing infrastructure (YOLO face detection, VLM vision processing, tool system, motion control, profile management) and adds new capabilities (face recognition, logo detection, bilingual language switching, persistent memory) while maintaining backward compatibility with existing features.

**Existing Foundation:**
- Python 3.10+ CLI application for Reachy Mini robot
- Real-time conversation via OpenAI Realtime API
- YOLOv8 face tracking with MediaPipe
- SmolVLM2 vision processing
- Extensible tool system (11 existing tools)
- Profile-based conversation management
- Motion control with emotion/dance library integration
- Web UI via Gradio for simulation mode

**New Capabilities Being Added:**
- Face recognition with persistent identity memory
- Road Ranger logo detection
- Bilingual English/Spanish conversation
- On-demand language switching
- Personalized greeting behaviors
- Social memory (interaction history)

---

## Success Criteria

Success means **Reachy creates authentic personal connections** through recognition and memory:

**User Experience Success:**
- Returning visitors feel recognized and remembered (name, language preference, past interactions)
- Language switching feels natural and immediate (both automatic and on-demand)
- Logo detection triggers appropriate brand enthusiasm and contextual conversation
- Conversations feel personalized based on recognition and history

**Technical Success:**
- Face recognition achieves 85%+ accuracy in office environment (good lighting, limited user set)
- Recognition latency under 2 seconds from face detection to name identification
- Logo detection successfully identifies Road Ranger branding in common scenarios
- Language switching occurs seamlessly mid-conversation without disrupting flow
- All face data stored locally (privacy-first, no cloud dependencies)

**Adoption Success:**
- 10+ people willingly enroll their faces and engage regularly
- Users actively request language switches and experience bilingual capability
- Face database grows organically through natural enrollment conversations
- System runs reliably on existing Reachy Mini hardware (no GPU required)

---

## Product Scope

### MVP - Minimum Viable Product

**Core Recognition & Memory:**
- Face detection using existing YOLO infrastructure (already working)
- Face recognition using face_recognition library with embedding extraction
- Local JSON storage for face database (name, embeddings, language preference, last_seen, interaction_count)
- Basic enrollment flow: user says "Remember me, I'm [name]" → system captures and stores face

**Bilingual Conversation:**
- English and Spanish language support
- Automatic language selection based on recognized person's stored preference
- On-demand language switching via voice command ("Switch to Spanish", "Habla en inglés")
- Bilingual greeting behaviors (personalized by recognition)

**Logo Detection:**
- Zero-shot Road Ranger logo detection using existing SmolVLM2 infrastructure
- Visual query: "Do you see a Road Ranger logo in this image?"
- Logo detection integrated into conversation context (triggers brand enthusiasm)

**Tool Integration:**
- New tool: `recognize_face()` - identifies person in current camera view
- New tool: `remember_face(name, language)` - enrolls new face with preferences
- New tool: `switch_language(language)` - manually switches conversation language
- Enhanced camera tool - includes recognition results in visual context

**Basic Personalization:**
- Greet recognized people by name
- Use stored language preference automatically
- Track basic interaction history (last_seen timestamp, interaction count)

### Growth Features (Post-MVP)

**Enhanced Recognition:**
- Multiple face embeddings per person (improved accuracy through sampling)
- Confidence-based greeting behaviors (high confidence → warm greeting by name, low confidence → "You look familiar...")
- Mis-recognition handling and correction workflows
- Face data update flows (person changes appearance - glasses, beard, etc.)

**Advanced Logo Detection:**
- Custom YOLO model trained on Road Ranger logo dataset (50-100 images)
- Fast, accurate logo detection (upgrade from VLM if performance needed)
- Multi-brand detection (competitors, partners, industry logos)
- Uniform recognition (detect Road Ranger staff attire)

**Rich Social Memory:**
- Conversation topic tracking (remember what you talked about last time)
- Relationship building over time (frequency-based familiarity)
- Notes and preferences storage per person
- Social graph awareness (who talks to whom)

**Proactive Behaviors:**
- Background recognition worker (auto-detect faces every 2-3 seconds)
- Proactive greetings when recognized face appears (no tool call needed)
- Context-aware conversation starters based on history

**Enhanced Language Features:**
- Auto-detect language from user speech patterns
- Mid-conversation language mixing for bilingual users
- Regional dialect support (Mexican Spanish, Castilian Spanish, etc.)
- Language preference learning (adjust based on user choices)

**Management & Privacy:**
- Admin interface for face database management
- User-initiated data deletion ("Forget me")
- Face data export and backup
- Privacy controls and consent workflows

### Vision (Future)

**Multi-Modal Recognition:**
- Voice fingerprinting combined with face recognition
- Gait recognition (identify by walking pattern)
- Multi-modal fusion for higher accuracy

**Emotional Intelligence:**
- Facial expression detection (mood awareness)
- Emotion-aware greeting adaptation
- Empathetic conversation based on detected emotional state

**Spatial & Temporal Awareness:**
- Remember where people were last seen
- Track movement patterns in workspace
- Time-of-day behavioral adaptation
- Contextual awareness (meeting mode, break time, focus time)

**Federated Learning:**
- Share face models across multiple Reachy Minis (distributed memory)
- Privacy-preserving recognition network
- Collective learning without centralized data storage

**Advanced Social Dynamics:**
- Group recognition and greeting (multiple people simultaneously)
- Social dynamics understanding
- Group conversation facilitation

---

## Functional Requirements

### Face Recognition & Identity Management

**FR1:** System detects faces in camera view using existing YOLO infrastructure

**FR2:** System extracts face embeddings from detected faces using face_recognition library

**FR3:** System compares extracted embeddings against stored face database to identify people

**FR4:** System recognizes people with 85%+ accuracy in good lighting conditions with frontal face view

**FR5:** System completes recognition within 2 seconds from face detection to name identification

**FR6:** System stores face data locally in JSON file format (no cloud storage)

**FR7:** System stores multiple data points per person: name, face embeddings (list), language preference, enrollment date, last seen timestamp, interaction count, optional notes

**FR8:** System handles unknown faces gracefully (no match in database)

**FR9:** System supports enrollment of new faces through conversational interaction

**FR10:** System captures 3-5 face samples during enrollment to improve recognition accuracy

**FR11:** System confirms successful enrollment with user feedback

**FR12:** System loads face database on startup and maintains in-memory cache for performance

**FR13:** System saves face database changes immediately to prevent data loss

### Bilingual Language Support

**FR14:** System conducts conversations in English language

**FR15:** System conducts conversations in Spanish language

**FR16:** System automatically selects language based on recognized person's stored preference

**FR17:** System switches language on-demand when user requests ("Switch to Spanish", "Habla en inglés", etc.)

**FR18:** System maintains conversation context when switching languages mid-conversation

**FR19:** System stores language preference per person in face database

**FR20:** System defaults to English for unrecognized people

**FR21:** System uses OpenAI Realtime API's voice and language capabilities for natural bilingual conversation

**FR22:** System prompts include bilingual personality and truckstop-themed conversational style

### Logo Detection & Brand Awareness

**FR23:** System detects Road Ranger logos in camera view using SmolVLM2 vision processing

**FR24:** System uses visual query approach: "Do you see a Road Ranger logo in this image?"

**FR25:** System integrates logo detection results into conversation context

**FR26:** System triggers brand enthusiasm and contextual responses when logo detected

**FR27:** System performs logo detection periodically (not continuous - resource efficient)

**FR28:** System identifies logo location/description when detected

### Personalized Greeting & Interaction

**FR29:** System greets recognized people by name

**FR30:** System greets unrecognized people with generic friendly greeting

**FR31:** System adjusts greeting based on interaction history (new vs. returning, frequency, recency)

**FR32:** System tracks last_seen timestamp for each recognized person

**FR33:** System increments interaction_count for each conversation with recognized person

**FR34:** System personalizes conversation based on recognition status and stored data

**FR35:** System engages in "shop talk" - truckstop and Road Ranger themed conversations

### Tool System Extensions

**FR36:** System provides `recognize_face()` tool that LLM can call to identify current person in view

**FR37:** `recognize_face()` tool returns: recognized name (or "unknown"), confidence level, language preference, last interaction info

**FR38:** System provides `remember_face(name, language)` tool for enrolling new faces

**FR39:** `remember_face()` tool captures multiple face samples, extracts embeddings, stores in database

**FR40:** System provides `switch_language(language)` tool for manual language switching

**FR41:** `switch_language()` tool accepts "en" or "es" and updates conversation prompt/behavior

**FR42:** System extends existing camera tool to include recognition metadata in responses

**FR43:** System provides tool documentation and integration with existing ToolDependencies system

### Privacy & Data Management

**FR44:** System stores only face embeddings (128-dimensional vectors), not original images

**FR45:** System keeps all face data local to Reachy Mini device (no cloud transmission)

**FR46:** System provides human-readable face database in JSON format

**FR47:** System allows manual editing of face database file for corrections

**FR48:** System handles face database corruption gracefully (validation on load)

### System Integration & Compatibility

**FR49:** System maintains backward compatibility with existing conversation features (emotions, dance, head tracking, etc.)

**FR50:** System integrates with existing profile system (can create Road Ranger Assistant profile)

**FR51:** System works with existing camera_worker infrastructure (30Hz frame buffering)

**FR52:** System extends existing tool system without breaking existing tools

**FR53:** System runs on existing Reachy Mini hardware (CPU-only, no GPU required)

**FR54:** System supports both physical robot mode and Gradio simulation mode

**FR55:** System maintains existing CLI interface and command-line arguments

---

## Non-Functional Requirements

### Performance

**NFR-P1: Recognition Speed**
- Face recognition completes within 2 seconds from detection to identification
- Logo detection completes within 3-5 seconds per query
- Language switching occurs within 500ms (prompt update only)

**NFR-P2: CPU Efficiency**
- Face recognition runs efficiently on CPU (no GPU required)
- Face embedding extraction: ~100ms per face
- Embedding comparison (distance calculation): <1ms per comparison
- Logo detection using SmolVLM2 acceptable latency (3-5 seconds periodic checks, not real-time)

**NFR-P3: Memory Usage**
- Face database cache: <10MB for 100 people (128-dimensional embeddings)
- JSON file size: <1MB for typical use (100 people with metadata)
- No memory leaks from recognition processing

**NFR-P4: Startup Time**
- Face database loads on startup: <500ms for 100 people
- face_recognition library lazy-loads on first use (avoid startup penalty)

### Security & Privacy

**NFR-S1: Local Storage**
- All face data stored locally on device, never transmitted to cloud
- Face database file permissions restricted to application user

**NFR-S2: Data Minimization**
- Store only embeddings (mathematical representations), not original face images
- Embeddings are not reversible to reconstruct faces

**NFR-S3: Graceful Degradation**
- System continues functioning if face database file missing or corrupted
- Recognition failures do not crash the application

**NFR-S4: User Consent**
- Enrollment requires explicit user interaction (verbal consent via conversation)
- Users can verify they were enrolled (system confirms after enrollment)

### Reliability

**NFR-R1: Recognition Accuracy**
- 85%+ accuracy in good office lighting with frontal faces
- Acceptable false negative rate (failing to recognize someone) but minimize false positives (wrong identification)

**NFR-R2: Database Persistence**
- Face data survives application restarts
- Database saves immediately after enrollment or changes
- JSON format allows manual recovery if needed

**NFR-R3: Error Handling**
- Graceful handling of camera errors, detection failures, missing dependencies
- Clear error messages for troubleshooting
- System logs recognition attempts and failures for debugging

### Scalability

**NFR-SC1: User Capacity**
- System supports 10-100 enrolled faces efficiently (target use case: office/desk companion)
- Linear search through embeddings acceptable for this scale (O(n) where n < 100)
- No need for complex indexing or approximate nearest neighbor algorithms at this scale

**NFR-SC2: Storage Scaling**
- JSON file format scales to hundreds of people without performance issues
- Consider sharding or optimization only if user base exceeds 500 people

### Integration

**NFR-I1: Dependency Management**
- Minimal new dependencies (face_recognition library primary addition)
- Dependencies must support CPU-only operation
- Compatible with existing uv/pip installation workflow

**NFR-I2: Backward Compatibility**
- Existing profiles and tools continue working unchanged
- Face recognition features are additive, not breaking changes
- Existing conversation flows unaffected if recognition not used

**NFR-I3: Extension Points**
- Recognition system designed to support future enhancements (voice recognition, multi-modal)
- Tool system remains extensible for additional recognition-related tools
- Database schema allows adding fields without breaking existing data

### Accessibility & Usability

**NFR-A1: Enrollment Simplicity**
- Enrollment achievable through natural conversation (no complex UI)
- Enrollment feedback clear and immediate
- Failed enrollment has clear guidance for retry

**NFR-A2: Language Switching UX**
- Language switching via natural voice commands (no technical commands)
- Language switch feedback immediate and clear
- Conversation context maintained across language switches

**NFR-A3: Error Recovery**
- Mis-recognition allows correction through conversation
- Clear feedback when face not recognized
- Graceful handling of edge cases (multiple faces, poor lighting, partial faces)

---

_This PRD captures the essence of Road Ranger Assistant - transforming Reachy Mini into a personalized bilingual desk companion that remembers people and creates authentic social connections through recognition and language._

_Created through collaborative discovery between Michelle and AI facilitator._
