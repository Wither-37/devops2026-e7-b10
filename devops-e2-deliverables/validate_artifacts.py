"""Check the four demo success responses and their local artifact handoffs."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQUIRED = {
    'DRAFT': {'DOCKERFILE', 'BUILD_LOG', 'VERIFY_LOG'},
    'FULL_CHECK': {'ACTUAL_GRAPH', 'DECLARED_GRAPH', 'ERROR_REPORT', 'EXECUTION_LOG'},
    'INCREMENTAL_CHECK': {'ACTUAL_GRAPH', 'ERROR_REPORT'},
    'REPAIR': {'GIT_PATCH', 'REPAIR_REPORT', 'BUILD_LOG', 'VERIFY_LOG', 'ERROR_REPORT'},
}


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def local_artifact(uri, mapping):
    path = (ROOT / mapping[uri]).resolve()
    if not path.is_relative_to((ROOT / 'examples/artifact-fixtures').resolve()):
        raise ValueError(f'Artifact escapes fixture directory: {uri}')
    if not path.is_file():
        raise ValueError(f'Artifact missing: {uri}')
    return path


def check_response(document, mapping):
    def require(condition, message):
        if not condition:
            raise ValueError(message)

    kind = document['job_type']
    require(document['schema_version'] == '0.1.0', 'schema version mismatch')
    require(document['status'] == 'SUCCEEDED' and document['error'] is None, 'invalid success state')
    output = document['output']
    artifacts = output['artifacts']
    require(REQUIRED[kind] <= {a['type'] for a in artifacts}, 'required artifact type missing')
    contents = {}
    for artifact in artifacts:
        path = local_artifact(artifact['uri'], mapping)
        require(hashlib.sha256(path.read_bytes()).hexdigest() == artifact['sha256'], 'SHA-256 mismatch')
        require(artifact['producer_job_id'] == document['job_id'], 'producer mismatch')
        require(artifact['commit'] == output['repository_commit'], 'commit mismatch')
        require(artifact['configuration_id'] == output['configuration_id'], 'configuration mismatch')
        if artifact['media_type'] == 'application/json':
            data = load(path)
            for key in ('commit', 'configuration_id', 'producer_job_id'):
                require(data[key] == artifact[key], f'payload {key} mismatch')
            contents[artifact['type']] = data
    summary = output['summary']
    if kind == 'FULL_CHECK':
        findings = contents['ERROR_REPORT']['findings']
        for label, typ in [('missing_count', 'MISSING'), ('redundant_count', 'REDUNDANT')]:
            require(summary[label] == sum(f['type'] == typ for f in findings), 'finding count mismatch')
    if kind == 'INCREMENTAL_CHECK':
        report = contents['ERROR_REPORT']
        for key, source in [('current_findings', 'findings'), ('added_findings', 'added_findings'), ('resolved_findings', 'resolved_findings')]:
            require(summary[key] == len(report[source]), 'incremental count mismatch')
        require(set(report['added_findings']) <= {f['finding_id'] for f in report['findings']}, 'added finding absent')
        require(not set(report['resolved_findings']) & {f['finding_id'] for f in report['findings']}, 'resolved finding still present')
    if kind == 'REPAIR':
        report = contents['REPAIR_REPORT']
        for key in ('accepted', 'build_passed', 'tests_passed'):
            require(report[key] is True and summary[key] is True, 'repair acceptance mismatch')
        require(report['recheck_missing_count'] == summary['recheck_missing_count'] == 0, 'recheck failed')
        require(contents['ERROR_REPORT']['findings'] == [], 'recheck findings remain')


def main():
    mapping = load(ROOT / 'artifact-map.json')
    seen = set()
    for path in sorted((ROOT / 'examples/responses').glob('*-succeeded.response.json')):
        document = load(path)
        check_response(document, mapping)
        seen.add(document['job_type'])
        print(f'PASS response/{path.name}')
    if seen != set(REQUIRED):
        raise ValueError('Missing success response')
    for uri in mapping:
        local_artifact(uri, mapping)
    # All URI references in requests and responses must be readable, including failure logs.
    def walk(value):
        if isinstance(value, dict):
            for item in value.values(): walk(item)
        elif isinstance(value, list):
            for item in value: walk(item)
        elif isinstance(value, str) and value.startswith('artifact://'):
            local_artifact(value, mapping)
    for folder in ('valid', 'responses'):
        for path in (ROOT / 'examples' / folder).glob('*.json'):
            walk(load(path))
    print(f'4/4 success responses passed; {len(mapping)} artifact mappings resolved and all request/response URI references resolved')
    print('Demo contract checks only; no real tool execution or HTTP integration.')


if __name__ == '__main__':
    main()
