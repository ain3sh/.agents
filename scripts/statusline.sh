#!/usr/bin/env bash

# Keep empty fields in place and keep control characters out of the terminal.
IFS=$'\x1f' read -r kind host model effort percent tokens cwd branch pr session version < <(
    jq -r '
        [
            .machine.kind, .machine.name,
            (if (.model.displayName | length) > 0 then .model.displayName else .model.id end),
            .model.reasoningEffort, .context.percentage, .context.tokens, .cwd,
            (if .pullRequest.kind == "remoteBranch" then .pullRequest.branch else null end),
            (if .pullRequest.kind == "pullRequest" then .pullRequest.label else null end),
            .sessionId, .version
        ] | map((. // "") | tostring | gsub("[[:cntrl:]]"; "")) | join("\u001f")
    '
) || exit 1

model=${model:-droid}
model=${model,,}
model=${model// /-}
[[ $cwd != / ]] && cwd=${cwd%/}
dir=${cwd##*/}
[[ $cwd == / ]] && dir=/
parent=${cwd%/*}
[[ $kind == remote ]] && host=${host:-remote}

reset=$'\033[0m'
sep=$' \033[38;2;128;128;128m◦\033[0m '
model_color=$'\033[38;2;186;133;232m'
session_color=$'\033[38;2;169;169;169m'
accent=$'\033[38;2;180;180;180m'
context_color=$'\033[38;2;255;204;102m'

if [[ ${1:-} == --handoff ]]; then
    host=${host:-${FACTORY_STATUSLINE_HOST:-$(hostname -s)}}
    if [[ $kind == remote ]]; then
        printf '📡 \033[1;38;2;255;179;71m%s%s' "$host" "$reset"
    else
        printf '💻 \033[1;38;2;132;211;255m%s%s' "$host" "$reset"
    fi
    printf '%s' "${sep}🤖 ${model_color}${model}${reset}"
    [[ -n $dir ]] && printf '%s' "${sep}📁 ${context_color}${dir}${reset}"
    [[ -n $session ]] && printf '%s' "${sep}${session_color}${session:0:8}${reset}"
    printf '\n'
    exit 0
fi

format_tokens() {
    local n=$1
    if (( n >= 1000000 )); then
        printf '%d.%02dM' "$((n / 1000000))" "$((n % 1000000 / 10000))"
    elif (( n >= 1000 )); then
        printf '%d.%02dk' "$((n / 1000))" "$((n % 1000 / 10))"
    else
        printf '%d' "$n"
    fi
}

time_color=$'\033[38;2;135;206;250m'
dir_color=$'\033[38;2;255;179;71m'
parents_color=$'\033[38;2;255;205;128m'
git_color=$'\033[38;2;152;195;121m'
pr_color=$'\033[38;2;132;211;255m'
py_color=$'\033[38;2;97;214;214m'
host_color=$'\033[38;2;106;159;181m'
if [[ -z $host ]]; then
    host=$(hostname -s)
    if [[ $host == factory-ain3sh ]]; then
        host=factory-laptop
    else
        host_color=$'\033[38;2;224;108;117m'
    fi
fi
white=$'\033[38;2;255;255;255m'

line="🕐 ${time_color}$(TZ=America/Los_Angeles date '+%H:%M')${reset}"
line+="${sep}🤖 ${model_color}${model}${effort:+-$effort}${reset}"
if [[ $percent =~ ^[0-9]+$ ]]; then
    [[ $percent == 0 ]] && percent='<1'
    context="$percent%"
    if [[ $tokens =~ ^[0-9]+$ ]]; then
        context+=" : $(format_tokens "$tokens")"
    fi
    line+=" ${accent}[${reset}${context_color}${context}${reset}${accent}]${reset}"
fi

if [[ -n $dir ]]; then
    line+="${sep}📁 ${dir_color}${dir}${reset}"
    if [[ -n $parent && $parent != "$cwd" ]]; then
        parents=${parent##*/}
        grandparent=${parent%/*}
        [[ -n $grandparent && $grandparent != "$parent" ]] && parents="${grandparent##*/}/$parents"
        line+=" ${accent}(${reset}${parents_color}${parents}${reset}${accent})${reset}"
    fi
fi

dirty=0
# The command runs on the viewer, even when cwd belongs to another machine.
if [[ $kind == local ]]; then
    if [[ -n ${VIRTUAL_ENV:-} ]]; then
        venv=${VIRTUAL_ENV%/}
        venv=${venv##*/}
        [[ $venv == .venv ]] && venv=venv
        line+="${sep}🐍 ${py_color}${venv}${reset}"
    fi

    if [[ -n $cwd ]]; then
        while IFS= read -r entry; do
            case $entry in
                '# branch.head '*) branch=${entry#\# branch.head } ;;
                '# '*) ;;
                *) ((dirty += 1)) ;;
            esac
        done < <(git --no-optional-locks -C "$cwd" status --porcelain=v2 --branch --no-ahead-behind --untracked-files=normal 2>/dev/null)
        if [[ $branch == '(detached)' ]]; then
            branch="detached@$(git -C "$cwd" rev-parse --short HEAD)"
        fi
    fi
fi

if [[ -n $branch || -n $pr ]]; then
    (( dirty )) && git_color=$'\033[38;2;204;136;255m'
    line+="${sep}🌿 "
    [[ -n $branch ]] && line+="${git_color}${branch}${reset}"
    (( dirty )) && line+=" ${white}(${reset}${git_color}${dirty}${reset}${white})${reset}"
    [[ -n $pr ]] && line+="${branch:+ }${accent}(${reset}${pr_color}${pr}${reset}${accent})${reset}"
fi

line+="${sep}💻 ${host_color}${host}${reset}"
[[ -n $session ]] && line+="${accent}/${reset}${session_color}${session}${reset}"
[[ -n $version ]] && line+=" ${accent}(v${version})${reset}"
printf '%s\n' "$line"
