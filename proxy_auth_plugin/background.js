
    chrome.proxy.settings.set({
        value: {
            mode: "fixed_servers",
            rules: {singleProxy: {scheme: "http", host: "brd.superproxy.io", port: 33335}}
        },
        scope: "regular"
    });
    function callbackFn(details) {
        return {authCredentials: {username: "brd-customer-hl_9776bd70-zone-maged-country-sa", password: "537hytom40rh"}};
    }
    chrome.webRequest.onAuthRequired.addListener(
        callbackFn,
        {urls: ["<all_urls>"]},
        ["blocking"]
    );
    