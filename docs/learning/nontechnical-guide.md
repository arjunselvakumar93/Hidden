# Hidden explained without technical jargon

Medical imaging systems produce large files and multiple steps must happen before research results can be reviewed. Hidden is a research prototype that follows a chest radiograph from storage through experimental AI processing and displays its status in one place.

Think of the system as a sequence of checks. It first accepts a reviewed or synthetic image and keeps the file private. It records that the image was received, validates the request, runs a research model and stores the result and processing history. Each step has its own record. A dashboard displays progress, processing times and service health so an engineer can identify where delays or failures occur.

The intended users are researchers, imaging informatics teams and engineering teams experimenting with reliable medical-imaging workflows. The software runs on CPU and has been tested with generated images in an isolated cloud-native environment and with a small approved real-image cohort locally.

The experiment demonstrates that the software can move imaging data through the pipeline, reproduce a history and recover after selected service failures. The model scores are experimental, and clinical accuracy, patient benefit and production reliability have not been established. The project is for research, education and engineering demonstrations.

See the [genuine synthetic dashboard screenshots](../screenshots/README.md) and [five-minute walkthrough](../demo.md).
