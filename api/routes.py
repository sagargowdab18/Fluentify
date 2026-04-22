from flask import Blueprint, request, jsonify
from core.engine import engine
from core.session import session_manager
from core.grammar import check_grammar
from voice.transcriber import transcriber

api_bp = Blueprint('api', __name__)

@api_bp.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok", "version": "1.0"})

@api_bp.route('/chat', methods=['POST'])
def chat():
    data = request.json or {}
    session_id = data.get('session_id', '')
    message = data.get('message', '')
    input_source = data.get('input_source', 'text')
    
    if not message:
        return jsonify({"error": "message is required"}), 400

    result = engine.process_message(session_id, message, input_source)
    # The session_id might be newly generated
    result["session_id"] = session_manager.get_or_create(session_id)
    
    return jsonify(result)

@api_bp.route('/transcribe', methods=['POST'])
def transcribe():
    if 'audio' not in request.files:
        return jsonify({"error": "No audio part"}), 400
        
    file = request.files['audio']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
        
    result = transcriber.transcribe(file)
    if "error" in result:
        return jsonify(result), 500
        
    return jsonify(result)

@api_bp.route('/mode', methods=['POST'])
def mode():
    data = request.json or {}
    session_id = data.get('session_id', '')
    requested_mode = data.get('mode', '')
    
    if requested_mode not in ["casual", "interview"]:
        return jsonify({"error": "Invalid mode"}), 400
        
    sid = session_manager.get_or_create(session_id)
    session_manager.set_mode(sid, requested_mode)
    
    msg = "Switched to casual conversation!" if requested_mode == "casual" else "Great! Let's start your mock interview. Ready? Here's your first question: Tell me about yourself."
    
    return jsonify({
        "status": "switched",
        "mode": requested_mode,
        "message": msg,
        "session_id": sid
    })

@api_bp.route('/feedback', methods=['POST'])
def feedback():
    data = request.json or {}
    sentence = data.get('sentence', '')
    if not sentence:
        return jsonify({"error": "sentence is required"}), 400
        
    result = check_grammar(sentence)
    return jsonify(result)

@api_bp.route('/history', methods=['GET'])
def history():
    session_id = request.args.get('session_id')
    if not session_id:
        return jsonify({"error": "session_id required"}), 400
        
    sid = session_manager.get_or_create(session_id)
    hist = session_manager.get_history(sid)
    
    return jsonify({"session_id": sid, "history": hist})

@api_bp.route('/score', methods=['GET'])
def score():
    session_id = request.args.get('session_id')
    if not session_id:
        return jsonify({"error": "session_id required"}), 400
        
    sid = session_manager.get_or_create(session_id)
    session = session_manager.get_session(sid)
    
    return jsonify({"session_id": sid, "scores": session.get("interview_scores", [])})
