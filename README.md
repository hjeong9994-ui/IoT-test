# 대리점 서류접수 시스템 MVP

## 구현 범위
- 업로드 즉시 품질검사 및 상태 전환 (DRAFT -> QUALITY_CHECKING -> NEEDS_SUPPLEMENT/READY_TO_SUBMIT)
- 원본/보정본/출력 PDF/메타데이터 분리 저장
- 확장자 + MIME + 시그니처 + 파싱 기반 파일 판별
- 이미지 자동 보정(밝기, 대비) 및 A4 출력 PDF 생성
- PDF 유형 검사(text/image/photo-pdf 의심/출력부적합)

## 저장 구조
`storage/{application_id}/`
- `originals/`
- `processed/`
- `print/`
- `metadata/`
- `audit/`

## 실행
```bash
pip install -r requirements.txt
uvicorn app.api.main:app --reload
```

## API
- `POST /applications`
- `POST /applications/{application_id}/documents/{document_type}`
- `POST /applications/{application_id}/submit`

## 제한사항
- 자동 보정은 출력 편의 용도이며 개인정보/서명/숫자값 추정 수정은 수행하지 않음
- 외부 이미지 보정 API 미사용 (서버 내부 처리)
- MVP 단계이므로 OCR 기반 항목 식별 정확도 평가는 미포함
