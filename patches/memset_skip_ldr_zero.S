.intel_syntax noprefix
.text
.global patch_start
# Replacement for the client's internal memset at VA 0xa61040 (file offset 0x661040).
# Skip memset(dest, 0, 0x48) calls made from the protected section (0x00c1a000..0x00d73000).
patch_start:
    cmp dword ptr [esp+0xc], 0x48
    jne normal
    cmp dword ptr [esp+8], 0
    jne normal
    mov eax, [esp]          # return address
    sub eax, 0x00c1a000
    cmp eax, 0x00159000
    jae normal
    mov eax, [esp+4]        # skipped: return dest
    ret
normal:
    push edi
    mov edi, [esp+8]
    mov eax, [esp+0xc]
    mov ecx, [esp+0x10]
    cld
    test ecx, ecx
    jz done
    rep stosb
done:
    mov eax, [esp+8]
    pop edi
    ret
