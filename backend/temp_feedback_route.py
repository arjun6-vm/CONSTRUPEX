
@app.route('/api/projects/<project_id>/results/<result_id>/feedback', methods=['POST'])
@jwt_required()
def submit_feedback(project_id, result_id):
    """Update user verification status on a detection result"""
    user_id = get_jwt_identity()
    project = Project.query.filter_by(id=project_id, user_id=user_id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404
        
    result = DetectionResult.query.filter_by(id=result_id, project_id=project_id).first()
    if not result:
        return jsonify({'message': 'Result not found'}), 404
        
    data = request.get_json()
    item_index = data.get('item_index')
    status = data.get('status')
    
    if item_index is None or status not in ['confirmed', 'rejected']:
        return jsonify({'message': 'Invalid feedback data'}), 400
        
    detection_data = dict(result.detection_data)
    if not detection_data or not isinstance(detection_data, dict):
        return jsonify({'message': 'No structured detection data to update'}), 400
        
    # Find the specific detection to update
    updated = False
    
    # Check new format results (from simulated flow)
    if 'detections' in detection_data:
        for img_res in detection_data['detections']:
            if 'constructions' in img_res:
                if 0 <= item_index < len(img_res['constructions']):
                    img_res['constructions'][item_index]['user_verification'] = status
                    updated = True
                    break
    # Fallback to older format structure
    elif 'detailed_analysis' in detection_data:
         if 0 <= item_index < len(detection_data['detailed_analysis']):
               detection_data['detailed_analysis'][item_index]['user_verification'] = status
               updated = True
               
    if updated:
        from sqlalchemy.orm.attributes import flag_modified
        result.detection_data = detection_data
        flag_modified(result, 'detection_data')
        db.session.commit()
        return jsonify({'message': f'Feedback {status} saved successfully', 'detection_data': detection_data})
    else:
        return jsonify({'message': 'Detection index out of bounds or unsupported format'}), 400
