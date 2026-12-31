# Files for ~ganesh on the Utah CS machine

These are NOT part of the published site (`tools/` is excluded in
`_config.yml`). They belong in `~/public_html/` on `users.cs.utah.edu`.

Copy them over:

    scp tools/utah-redirect/.htaccess   <you>@<cs-host>:~/public_html/
    scp tools/utah-redirect/index.html  <you>@<cs-host>:~/public_html/index-NEW.html

Then on that machine, keep a copy of the old page before swapping:

    cd ~/public_html
    cp index.html index-OLD-$(date +%Y%m%d).html
    mv index-NEW.html index.html

Check from anywhere:

    curl -sI https://users.cs.utah.edu/~ganesh/ | head -3     # 301 => .htaccess works
    curl -sI https://users.cs.utah.edu/~ganesh/science06.html | head -1   # must stay 200
    curl -sI https://users.cs.utah.edu/~ganesh/bio-2024.txt   | head -1   # must stay 200
