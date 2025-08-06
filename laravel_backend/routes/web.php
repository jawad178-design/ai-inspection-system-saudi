<?php

use Illuminate\Support\Facades\Route;

/*
|--------------------------------------------------------------------------
| Web Routes
|--------------------------------------------------------------------------
|
| Here is where you can register web routes for your application. These
| routes are loaded by the RouteServiceProvider and all of them will
| be assigned to the "web" middleware group. Make something great!
|
*/

Route::get('/', function () {
    return view('welcome');
});

// Serve static HTML files
Route::get('/ai-engineer-dashboard.html', function () {
    return response()->file(public_path('ai-engineer-dashboard.html'));
});

Route::get('/client-dashboard.html', function () {
    return response()->file(public_path('client-dashboard.html'));
});

Route::get('/engineer-inspection-dashboard.html', function () {
    return response()->file(public_path('engineer-inspection-dashboard.html'));
});

Route::get('/index.html', function () {
    return response()->file(public_path('index.html'));
});
