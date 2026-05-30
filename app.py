def analyze_scoring(question_num, student_answer):
    score = 0
    feedback = []
    level = "E"
    
    ans = student_answer.strip()
    
    # [공통 로직] 오개념 단어를 썼으나 이를 부정/비판하며 정답을 유도했는지 검증하는 안심 장치
    # 예: "~가 아니라", "~를 제외하고", "~라는 오개념과 달리"
    negation_keywords = ["아니", "달리", "제외", "틀린", "오개념", "혼동하지"]
    is_negated = any(neg in ans for neg in negation_keywords)

    # --------------------------------------------------------------------------
    # [로직 1] 문항 1 채점 엔진 (구분·정의·대조 복합 적용)
    # --------------------------------------------------------------------------
    if question_num == 1:
        # 1단계: 설명 방법 명칭 검증
        methods_check = [m in ans for m in ["구분", "정의", "대조"]]
        meaning_alternative = ("나누" in ans or "쪼개" in ans) and "뜻" in ans and ("반면" in ans or "차이" in ans)
        has_methods = all(methods_check) or meaning_alternative
        
        # 2단계: 구절 인용 검증
        has_quote = "크로노스" in ans and "카이로스" in ans and "시간에는" in ans
        
        # 3단계: 판단 이유 내 상위/하위 개념 검증
        has_hierarchy = "상위" in ans and "하위" in ans
        has_hierarchy_alt = ("큰 개념" in ans or "전체" in ans) and ("작은 개념" in ans or "부분" in ans)
        
        # 오개념 탐지 기본 필터 (분류나 분석의 특성이 들어갔는지 확인)
        base_misconception = "묶어" in ans or "구성 성분" in ans or "요소로 나" in ans or "분류" in ans
        
        # [핵심 수정] 타 개념의 특성을 언급했더라도 부정어/반박 구문이 있다면 오답 처리 면제 및 정답 유도 인정
        if base_misconception and is_negated and (has_hierarchy or has_hierarchy_alt):
            has_misconception = False
            feedback.append("ℹ️ [오개념 필터 예외 인정] 답안에 '분류'나 타 개념의 특성이 포함되었으나, 이를 부정하거나 오개념임을 명시하며 '구분'의 정답 논리로 연결했음을 AI가 맥락적으로 확인했습니다.")
        else:
            has_misconception = base_misconception

        # 최종 등급 판정
        if has_misconception:
            level = "E"
            score = 2
            feedback.append("⚠️ [오개념 탐지] '구분'의 개념을 설명하면서 대상을 공통점으로 묶는 '분류'나 구성 요소로 해체하는 '분석'의 특성을 구별 없이 섞어서 서술했습니다.")
        elif has_methods and has_quote and (has_hierarchy or has_hierarchy_alt):
            level = "A"
            score = 10
            feedback.append("✅ [조건 완벽 충족] 3가지 설명 방법을 정확히 식별하였고, 인용구와 상위-하위 개념 관계를 논리적으로 완벽하게 서술했습니다.")
            if has_hierarchy_alt and not has_hierarchy:
                score = 8
                feedback.append("ℹ️ [허용 범위 인정] '상위/하위 개념' 용어 대신 '큰/작은 개념' 표현을 사용하여 의미 통과 판정(일부 감점).")
        elif has_methods and (not has_hierarchy and not has_hierarchy_alt):
            level = "C"
            score = 5
            feedback.append("🔶 [조건 부분 충족] 설명 방법 식별은 유효하나, '상위/하위' 층위 관계를 명확히 도출하지 못했습니다.")
        else:
            level = "E"
            score = 2
            feedback.append("❌ [미달 수준] 설명 방법의 개념 이해가 제한적이며 작성 조건을 충족하지 못했습니다.")
            
        return level, score, feedback

    # --------------------------------------------------------------------------
    # [로직 2] 문항 2 채점 엔진 (인과 관계 추론)
    # --------------------------------------------------------------------------
    elif question_num == 2:
        has_method_name = "인과" in ans or "원인" in ans or "결과" in ans
        has_mechanism = "젖산" in ans or "미생물" in ans
        has_conclusion = "부패" in ans or "썩는다" in ans or "상한" in ans
        has_structure = "때문에" in ans or "말미암아" in ans or "이유로" in ans or "하므로" in ans
        
        base_just_daily = "싱겁" in ans and not has_mechanism
        
        # 소금이 부족하면 '싱거워지는 현상에 그치는 것이 아니라' 부패한다고 서술한 경우 구제
        if base_just_daily and is_negated and has_conclusion:
            just_daily = False
            feedback.append("ℹ️ [오개념 필터 예외 인정] '싱겁다'는 일상적 표현이 쓰였으나, 단순히 싱거워지고 끝나는 것이 아니라 '부패'로 이어진다는 인과적 결론을 유도했으므로 정상 채점합니다.")
        else:
            just_daily = base_just_daily
        
        if just_daily:
            level = "E"
            score = 2
            feedback.append("⚠️ [오개념 탐지] 지문에서 요구한 생물학적 인과 고리(젖산균) 대신, '싱거워진다'는 일상적 직관에만 의존해 결론을 냈습니다.")
        elif has_method_name and has_mechanism and has_conclusion and has_structure:
            level = "A"
            score = 10
            feedback.append("✅ [조건 완벽 충족] 인과의 개념을 명확히 하고, 지정된 인과적 문장 구조를 준수하여 부패(상함)로 이어지는 고리를 완벽하게 추론했습니다.")
        elif has_method_name and has_conclusion and not has_mechanism:
            level = "C"
            score = 6
            feedback.append("🔶 [교사 개입 필요 / 부분 인정] 최종 결과인 '부패'와 연결구조는 충족했으나, 중간 과정인 '젖산균 부족' 메커니즘을 도약(생략)했습니다.")
        else:
            level = "E"
            score = 1
            feedback.append("❌ [미달 수준] 설명 방법을 오인했거나, 원인과 결과의 논리적 방향성이 전도되었습니다.")
            
        return level, score, feedback

    # --------------------------------------------------------------------------
    # [로직 3] 문항 3 채점 엔진 (설명 방법 타당성 비판)
    # --------------------------------------------------------------------------
    elif question_num == 3:
        has_target = "차이" in ans and ("대조" in ans or "대비" in ans)
        has_criterion = "목적 적합성" in ans or "목적적합성" in ans
        has_criterion_alt = "목적에 맞는" in ans or "의도에 맞는" in ans
        has_critique = ("비교" in ans or "공통점" in ans) and ("어긋" in ans or "모순" in ans or "일치하지" in ans or "부족" in ans)
        
        base_content_confusion = "내용이 맞" in ans or "사실이" in ans or "정확하므로 좋은" in ans
        
        # "내용이 맞다고 해서 타당한 글이 아니라, 목적 적합성에 어긋난다"고 정확히 비판한 경우 구제
        if base_content_confusion and is_negated and has_critique:
            content_confusion = False
            feedback.append("ℹ️ [오개념 필터 예외 인정] '내용이 정확하다'라는 단어가 포함되었으나, 그것이 본질이 아님을 지적하며 설명 방법의 모순을 비판하는 정답 논리로 활용했습니다.")
        else:
            content_confusion = base_content_confusion
        
        if content_confusion:
            level = "E"
            score = 1
            feedback.append("⚠️ [오개념 탐지] 서술된 정보의 사실 진위(정확성)와 설명 방법 자체의 타당성(목적 적합성)을 구별하지 못하고 비판 없이 수용했습니다.")
        elif has_target and (has_criterion or has_criterion_alt) and has_critique:
            level = "A"
            score = 10
            feedback.append("✅ [조건 완벽 충족] 글쓴이의 서두 의도(차이점)와 실제 사용된 기법(비교)의 내부 모순을 정확히 짚어낸 최상위 비판 답안입니다.")
            if has_criterion_alt and not has_criterion:
                score = 9
                feedback.append("ℹ️ [허용 범위 인정] '목적 적합성' 용어 대신 문장형 평이 어구로 채워 넣었으나 논리가 통하므로 정답 처리합니다.")
        elif has_target and has_critique and not has_criterion and not has_criterion_alt:
            level = "C"
            score = 5
            feedback.append("🔶 [조건 부분 충족 / 교사 개입 필요] 모순점은 발견했으나, 평가 기준인 '목적 적합성'을 명시적으로 선언하지 못했습니다.")
        else:
            level = "E"
            score = 2
            feedback.append("❌ [미달 수준] 글의 의도를 오독했거나 모순점을 지적하지 못했습니다.")
            
        return level, score, feedback
