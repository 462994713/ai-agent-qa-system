from flask import Flask, request, jsonify, render_template
import os
import json
from course_qa_agent_simple import CourseQAAgent

app = Flask(__name__)

# 初始化QA Agent
def init_qa_agent():
    try:
        # 尝试不同的路径
        possible_paths = [
            'course_materials.json',
            './course_materials.json',
            os.path.join(os.path.dirname(__file__), 'course_materials.json')
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                return CourseQAAgent(path)
        
        # 如果文件不存在，创建默认的
        print("警告：未找到course_materials.json，使用默认配置")
        return CourseQAAgent()
    except Exception as e:
        print(f"初始化QA Agent失败：{e}")
        return None

qa_agent = init_qa_agent()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/knowledge')
def knowledge():
    return render_template('knowledge.html')

@app.route('/ask', methods=['POST'])
def ask():
    try:
        data = request.get_json()
        question = data.get('question', '').strip()
        
        if not question:
            return jsonify({'success': False, 'message': '问题不能为空'})
        
        if not qa_agent:
            return jsonify({'success': False, 'message': 'QA系统未正确初始化'})
        
        answer = qa_agent.answer_question(question)
        return jsonify({'success': True, 'answer': answer})
    
    except Exception as e:
        print(f"处理问题时出错：{e}")
        return jsonify({'success': False, 'message': f'处理问题时出错：{str(e)}'})

@app.route('/health')
def health():
    return jsonify({
        'status': 'healthy',
        'qa_agent_status': 'initialized' if qa_agent else 'failed'
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    debug = os.environ.get('FLASK_ENV') == 'development'
    print(f"启动服务器，端口：{port}")
    app.run(host='0.0.0.0', port=port, debug=debug)