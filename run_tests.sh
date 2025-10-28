#!/bin/bash
set -e

echo "=== Comprehensive Project Test Suite ==="
echo ""

# Colors
GREEN='\033[0.32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Track results
PASSED=0
FAILED=0
SKIPPED=0

test_result() {
    if [ $1 -eq 0 ]; then
        echo -e "${GREEN}✓ PASS${NC}: $2"
        ((PASSED++))
    else
        echo -e "${RED}✗ FAIL${NC}: $2"
        ((FAILED++))
    fi
}

skip_test() {
    echo -e "${YELLOW}⊘ SKIP${NC}: $1"
    ((SKIPPED++))
}

echo "## 1. Prerequisites Check"
echo "---"

# Check Python
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version)
    test_result 0 "Python installed: $PYTHON_VERSION"
else
    test_result 1 "Python 3 not found"
fi

# Check FFmpeg
if command -v ffmpeg &> /dev/null; then
    FFMPEG_VERSION=$(ffmpeg -version | head -1)
    test_result 0 "FFmpeg installed"
else
    test_result 1 "FFmpeg not found"
fi

# Check Docker
if command -v docker &> /dev/null; then
    test_result 0 "Docker installed"
else
    skip_test "Docker not found (optional for local testing)"
fi

# Check docker-compose
if command -v docker-compose &> /dev/null; then
    test_result 0 "docker-compose installed"
else
    skip_test "docker-compose not found (optional for local testing)"
fi

echo ""
echo "## 2. File Structure Check"
echo "---"

# Check critical files
FILES=(
    ".env.example"
    "docker-compose.yml"
    "README.md"
    "process_video"
    "api/app.py"
    "api/Dockerfile"
    "worker/tasks.py"
    "worker/Dockerfile"
    "worker/pipeline/pipeline.py"
    "worker/pipeline/transcribe.py"
    "worker/pipeline/shots.py"
    "worker/pipeline/thumbnails.py"
    "worker/pipeline/summarize.py"
    "worker/pipeline/clips.py"
    "worker/pipeline/ingest.py"
    "common/config.py"
    "common/models.py"
    "common/db.py"
    "common/s3.py"
    "tools/thumbnail_gen.py"
    "tools/clip_maker.py"
    "tools/highlight_select.py"
    "tests/test_transcribe.py"
    "tests/test_shots.py"
    "tests/test_summarize.py"
    "tests/test_integration.py"
    "sample/generate_test_video.py"
)

for file in "${FILES[@]}"; do
    if [ -f "$file" ]; then
        test_result 0 "File exists: $file"
    else
        test_result 1 "File missing: $file"
    fi
done

echo ""
echo "## 3. Python Syntax Check"
echo "---"

# Check Python files compile
python3 -m py_compile api/app.py 2>/dev/null && test_result 0 "api/app.py syntax" || test_result 1 "api/app.py syntax"
python3 -m py_compile worker/tasks.py 2>/dev/null && test_result 0 "worker/tasks.py syntax" || test_result 1 "worker/tasks.py syntax"
python3 -m py_compile worker/pipeline/*.py 2>/dev/null && test_result 0 "worker/pipeline/*.py syntax" || test_result 1 "worker/pipeline/*.py syntax"
python3 -m py_compile common/*.py 2>/dev/null && test_result 0 "common/*.py syntax" || test_result 1 "common/*.py syntax"
python3 -m py_compile tools/*.py 2>/dev/null && test_result 0 "tools/*.py syntax" || test_result 1 "tools/*.py syntax"

echo ""
echo "## 4. Sample Video Generation"
echo "---"

if [ -f "sample/test_video.mp4" ]; then
    test_result 0 "Test video already exists"
else
    python3 sample/generate_test_video.py 2>&1 > /dev/null && test_result 0 "Test video generated" || test_result 1 "Test video generation failed"
fi

echo ""
echo "## 5. YouTube Starter (Node.js)"
echo "---"

if [ -d "youtube_starter/node" ]; then
    cd youtube_starter/node
    if [ -f "package.json" ]; then
        test_result 0 "Node.js package.json exists"
    else
        test_result 1 "Node.js package.json missing"
    fi
    cd ../..
fi

echo ""
echo "## 6. YouTube Starter (Python)"
echo "---"

if [ -d "youtube_starter/python" ]; then
    FILES_PY=(
        "youtube_starter/python/auth.py"
        "youtube_starter/python/list_videos.py"
        "youtube_starter/python/fetch_metrics.py"
        "youtube_starter/python/requirements.txt"
    )
    for file in "${FILES_PY[@]}"; do
        if [ -f "$file" ]; then
            test_result 0 "File exists: $(basename $file)"
        else
            test_result 1 "File missing: $(basename $file)"
        fi
    done
fi

echo ""
echo "## 7. Playwright Harness"
echo "---"

if [ -d "playwright_harness" ]; then
    FILES_PW=(
        "playwright_harness/package.json"
        "playwright_harness/playwright.config.ts"
        "playwright_harness/tests/player.spec.ts"
        "playwright_harness/.github/workflows/playwright.yml"
    )
    for file in "${FILES_PW[@]}"; do
        if [ -f "$file" ]; then
            test_result 0 "File exists: $(basename $file)"
        else
            test_result 1 "File missing: $(basename $file)"
        fi
    done
fi

echo ""
echo "## 8. Documentation"
echo "---"

DOCS=(
    "README.md"
    "ACCEPTANCE_TESTS.md"
    "PROJECT_SUMMARY.md"
    "IMPLEMENTATION_CHECKLIST.md"
    "youtube_starter/README.md"
    "playwright_harness/README.md"
    "youtube_oauth/README.md"
)

for doc in "${DOCS[@]}"; do
    if [ -f "$doc" ]; then
        test_result 0 "Doc exists: $doc"
    else
        test_result 1 "Doc missing: $doc"
    fi
done

echo ""
echo "=== Test Summary ==="
echo "---"
echo -e "${GREEN}Passed:${NC} $PASSED"
echo -e "${RED}Failed:${NC} $FAILED"
echo -e "${YELLOW}Skipped:${NC} $SKIPPED"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All critical tests passed!${NC}"
    exit 0
else
    echo -e "${RED}✗ Some tests failed. See above for details.${NC}"
    exit 1
fi
