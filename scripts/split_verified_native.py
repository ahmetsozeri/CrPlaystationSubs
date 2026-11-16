"""Transport a CI-verified native EXE+APK release as small checksum parts.

This does not assert PlayStation or ONVO HDMI functionality. It repairs a
chat download transport that truncated the previously published ~392MB ZIP.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

BLOCK = 4 * 1024 * 1024


def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as file:
        for block in iter(lambda: file.read(BLOCK), b''):
            h.update(block)
    return h.hexdigest()


def verify_native(path):
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError('Original native release ZIP CRC failed')
        root = 'CrPlaystationSubs_release/'
        if not {root+'CrPlaystationSubs/CrPlaystationSubs.exe',
                root+'CrPlaystationSubs_TV_debug.apk',
                root+'DELIVERY_BUNDLE.json'}.issubset(archive.namelist()):
            raise ValueError('Native release is missing EXE, APK or manifest')
        doc = json.loads(archive.read(root+'DELIVERY_BUNDLE.json'))
        if (doc.get('status') != 'build_artifacts_verified' or
                doc.get('product_ready') is not False or
                doc.get('real_ps5_session_confirmed') is not False or
                doc.get('onvo_hdmi_overlay_confirmed') is not False):
            raise ValueError('Invalid or misleading hardware-release evidence')


def split_release(source, outdir, expected_sha, part_mib=48):
    source, outdir = Path(source).resolve(), Path(outdir).resolve()
    if not re.fullmatch(r'[0-9a-f]{64}', expected_sha):
        raise ValueError('Expected official SHA256 is required')
    if not source.is_file() or not 1 <= part_mib <= 128:
        raise ValueError('Invalid native source file or part size')
    if outdir.exists() and any(outdir.iterdir()):
        raise FileExistsError('Refusing to replace existing chunk files')
    if sha256_file(source) != expected_sha:
        raise ValueError('Source ZIP is truncated or checksum mismatch')
    verify_native(source)
    outdir.mkdir(parents=True, exist_ok=True)
    size = part_mib * 1024 * 1024
    parts = []
    with source.open('rb') as infile:
        i = 0
        while True:
            name = f'part-{i:02d}'
            out = outdir/name
            count = 0
            h = hashlib.sha256()
            with out.open('wb') as stream:
                while count < size:
                    data = infile.read(min(BLOCK, size-count))
                    if not data:
                        break
                    stream.write(data)
                    h.update(data)
                    count += len(data)
            if count == 0:
                out.unlink()
                break
            parts.append({'file':name,'bytes':count,'sha256':h.hexdigest()})
            i += 1
    record = {'schema':1,'source_filename':source.name,
              'sha256':expected_sha,'bytes':source.stat().st_size,
              'product_ready':False,'physical_hdmi_acceptance':False,
              'parts':parts}
    (outdir/'PARTS.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
    return record


def reassemble(directory, output):
    directory, output = Path(directory).resolve(), Path(output).resolve()
    if output.exists() or directory in output.parents:
        raise ValueError('Unsafe destination or already exists')
    record = json.loads((directory/'PARTS.json').read_text(encoding='utf8'))
    if record.get('product_ready') is not False or record.get('physical_hdmi_acceptance') is not False:
        raise ValueError('Misleading physical device acceptance')
    expected_names = [f'part-{i:02d}' for i in range(len(record['parts']))]
    if [item['file'] for item in record['parts']] != expected_names or not expected_names:
        raise ValueError('Missing, out of order, or duplicate part entries')
    tmp = output.with_name(output.name+'.incomplete')
    tmp.unlink(missing_ok=True)
    output.parent.mkdir(parents=True,exist_ok=True)
    try:
        with tmp.open('wb') as dest:
            for part in record['parts']:
                src = directory/part['file']
                if src.is_symlink() or not src.is_file() or src.stat().st_size != part['bytes']:
                    raise ValueError('Missing or truncated native chunk: '+part['file'])
                if sha256_file(src) != part['sha256']:
                    raise ValueError('Corrupted native chunk: '+part['file'])
                with src.open('rb') as stream:
                    for data in iter(lambda:stream.read(BLOCK),b''):
                        dest.write(data)
        if tmp.stat().st_size != record['bytes'] or sha256_file(tmp) != record['sha256']:
            raise ValueError('Reassembled ZIP failed original SHA256')
        verify_native(tmp)
        tmp.replace(output)
    finally:
        tmp.unlink(missing_ok=True)
    return {'sha256':record['sha256'],'bytes':record['bytes'],'crc':True,
            'product_ready':False,'physical_hdmi_acceptance':False}


def main():
    p = argparse.ArgumentParser()
    sub=p.add_subparsers(dest='action',required=True)
    a=sub.add_parser('split')
    a.add_argument('--source',type=Path,required=True)
    a.add_argument('--output-dir',type=Path,required=True)
    a.add_argument('--sha256',required=True)
    a.add_argument('--part-mib',type=int,default=48)
    b=sub.add_parser('join')
    b.add_argument('--parts-dir',type=Path,required=True)
    b.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    try:
        result = split_release(args.source,args.output_dir,args.sha256,args.part_mib) if args.action=='split' else reassemble(args.parts_dir,args.output)
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as e:
        print('BINARY DELIVERY BLOCKED:',e,file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2))
    return 0


if __name__=='__main__':
    sys.exit(main())
