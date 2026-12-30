# 기여 및 형상관리 규칙

## 브랜치

- `main`: 검증이 끝난 통합 브랜치
- `feature/<기능명>`: 기능 개발
- `fix/<문제명>`: 버그 수정
- `docs/<문서명>`: 문서 수정

## 작업 순서

```bash
git switch -c feature/add-rule
git add .
git commit -m "feat: add request blocking rule"
git push -u origin feature/add-rule
```

이후 GitHub에서 `main`을 대상으로 Pull Request를 생성합니다.

## 커밋 메시지

- `feat`: 기능 추가
- `fix`: 버그 수정
- `test`: 테스트 추가·수정
- `docs`: 문서 수정
- `refactor`: 동작 변경 없는 구조 개선
- `ci`: CI/CD 설정 변경

## 병합 기준

- Pull Request 설명 작성
- 관련 테스트 통과
- GitHub Actions 성공
- 최소 1명의 팀원 리뷰
- 보안 검사 결과 확인

## 배포 기준

`main` 브랜치에 병합된 변경만 Docker 이미지 빌드·배포 대상으로 취급합니다.
